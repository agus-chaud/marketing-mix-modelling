"""Fit several versions of the MMM on many simulated datasets and grade them against the truth.

The versions, the seeds and the grading rule were fixed beforehand in
06_resultados/evaluacion/preregistro.md. Results go to 06_resultados/evaluacion/.
Finished datasets are skipped, so the script can be stopped and started again.

Usage (from the project root). It takes from half an hour to a few hours, depending on the cores:
    python 04_scripts/evaluar_muchos_datasets.py --workers 4
"""
import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(name, "1")  # one core per dataset

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np
import pandas as pd
from scipy.optimize import minimize

OUT_DIR = ROOT / "06_resultados" / "evaluacion"
SEEDS = range(101, 131)
SAMPLER = dict(chains=4, cores=1, tune=500, draws=500, target_accept=0.95)
PRECISE_SD = 500.0
LIMIT = 0.30


def spend_share_sigmas(df, channels):
    """Prior sd proportional to spend, with the same total as the baseline. TV has no EUR: 1/8."""
    spend = df[channels].sum()
    share = spend.drop("tv_grp") / spend.drop("tv_grp").sum() * 7 / 8
    share["tv_grp"] = 1 / 8
    return (1.7 * share[channels]).tolist()


def best_plan(kyc, current):
    """Same budget, +/-30% per channel: the split that maximizes kyc(spend)."""
    scale, kyc_now = current.sum(), kyc(current)  # both sides near 1, so the optimizer is stable
    result = minimize(lambda x: -kyc(x * scale) / kyc_now, current / scale, method="SLSQP",
                      bounds=[((1 - LIMIT) * c, (1 + LIMIT) * c) for c in current / scale],
                      constraints=[{"type": "eq", "fun": lambda x: x.sum() - 1}],
                      options={"maxiter": 500, "ftol": 1e-10})
    if not result.success:
        raise RuntimeError(result.message)
    return result.x * scale


def evaluate(seed: int, sampler: dict) -> tuple[list[dict], list[dict]]:
    import warnings

    warnings.filterwarnings("ignore")
    os.chdir(ROOT)
    from pymc_extras.prior import Prior

    from mmm_neobank.datos import BRAND, CHANNELS, TARGET, X_COLS
    from mmm_neobank.experimento import go_dark_effect
    from mmm_neobank.metricas import contribution_table
    from mmm_neobank.modelo import build_model_config, convergence_report, fit_mmm, target_scale
    from mmm_neobank.verdad import run_lab, true_contribution, true_steady_kyc

    lab, _ = run_lab(seed)
    df = lab["S"]["df"].assign(week_start=lambda d: pd.to_datetime(d["weekstart"]), time_index=np.arange(104))
    df["trend"] = df["time_index"] / 103
    during = lab["out"].assign(time_index=np.arange(104, 112))
    X, y = df[X_COLS], df[TARGET].astype(float)
    truth = pd.Series({ch: true_contribution(lab, ch, lab["S"]["media"][ch]).sum() for ch in CHANNELS})

    # Two experiments on Brand: the go-dark of notebook 04 and an ideal one, unbiased and with sd = 500.
    x_brand = df[BRAND].tail(13).mean()
    true_effect = float(true_steady_kyc(lab, BRAND, x_brand))
    ideal = float(np.random.default_rng([seed, 3]).normal(true_effect, PRECISE_SD))
    experiments = {"calibrado": go_dark_effect(df, during), "calibrado_ideal": (ideal, PRECISE_SD)}

    def lift(effect, sd):
        return pd.DataFrame([{"channel": BRAND, "x": x_brand, "delta_x": -x_brand, "delta_y": -effect, "sigma": sd}])

    by_spend = build_model_config()
    by_spend["saturation_beta"] = Prior("HalfNormal", sigma=spend_share_sigmas(df, CHANNELS), dims="channel")
    versions = {
        "base": {},
        "calibrado": {"lift_table": lift(*experiments["calibrado"])},
        "calibrado_ideal": {"lift_table": lift(*experiments["calibrado_ideal"])},
        "priors_iguales": {"model_config": build_model_config(1.7 / 8, 1.7 / 8)},
        "priors_por_gasto": {"model_config": by_spend},
    }

    # Budget: average spend of the last 13 weeks, TV out (DEC-019).
    channels = [ch for ch in CHANNELS if ch != "tv_grp"]
    current = df[channels].tail(13).mean().to_numpy()

    def true_kyc(spend):
        return sum(true_steady_kyc(lab, ch, s) for ch, s in zip(channels, spend))

    def true_gain(plan):
        return float(true_kyc(plan) - true_kyc(current))

    rule = current.copy()
    largest = rule.argmax()
    others = np.arange(len(rule)) != largest
    rule[others] *= 1 + LIMIT * current[largest] / current[others].sum()
    rule[largest] *= 1 - LIMIT
    ceiling, rule_gain = true_gain(best_plan(true_kyc, current)), true_gain(rule)

    channel_rows, summary_rows, fitted = [], [], {}
    for version, options in versions.items():
        effect, sd = experiments.get(version, (np.nan, np.nan))
        discarded = effect <= 0  # a non-positive lift cannot calibrate the curve: the analyst keeps the baseline
        if discarded:
            mmm, idata = fitted["base"]
        else:
            mmm, idata = fit_mmm(X, y, random_seed=seed, **options, **sampler)
        fitted[version] = (mmm, idata)

        table = contribution_table(mmm, idata, y.sum())
        for ch in CHANNELS:
            row = table.loc[ch]
            channel_rows.append({"seed": seed, "version": version, "channel": ch, "truth": truth[ch],
                                 "mean": row["mean"], "q05": row["q05"], "q95": row["q95"]})

        post = idata.posterior
        lam = post["saturation_lam"].stack(s=("chain", "draw")).sel(channel=channels).values
        beta = post["saturation_beta"].stack(s=("chain", "draw")).sel(channel=channels).values
        x_scale = mmm.scalers["_channel"].sel(channel=channels).values

        def model_kyc(spend):
            z = np.exp(-lam * (spend / x_scale)[:, None])
            return (beta * (1 - z) / (1 + z)).mean(axis=1).sum() * target_scale(mmm)

        plan = best_plan(model_kyc, current)
        checks = convergence_report(idata)[1].set_index("metric")["value"]
        summary_rows.append({
            "seed": seed, "version": version, "discarded_experiment": discarded,
            "experiment_effect": effect, "experiment_sd": sd, "true_effect": true_effect,
            "promised_gain": model_kyc(plan) - model_kyc(current), "real_gain": true_gain(plan),
            "best_possible_gain": ceiling, "simple_rule_gain": rule_gain,
            "max_rhat": checks["max r-hat"], "min_ess": min(checks["min ESS bulk"], checks["min ESS tail"]),
            "divergences": checks["divergences"],
        })
    return channel_rows, summary_rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--workers", type=int, default=2, help="datasets fitted at the same time")
    parser.add_argument("--seeds", type=int, nargs="+", default=list(SEEDS))
    parser.add_argument("--out", type=Path, default=OUT_DIR)
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    files = args.out / "por_canal.csv", args.out / "por_dataset.csv"
    done = set(pd.read_csv(files[1])["seed"]) if files[1].exists() else set()
    pending = [s for s in args.seeds if s not in done]
    print(f"{len(pending)} datasets to run, {len(done)} already done", flush=True)

    with ProcessPoolExecutor(args.workers) as pool:
        jobs = {pool.submit(evaluate, seed, SAMPLER): seed for seed in pending}
        for job in as_completed(jobs):
            for path, rows in zip(files, job.result()):
                pd.DataFrame(rows).to_csv(path, mode="a", header=not path.exists(), index=False)
            print(f"dataset {jobs[job]} done", flush=True)

    for path in files:  # same order whatever the number of workers
        pd.read_csv(path).sort_values("seed", kind="stable").to_csv(path, index=False)


if __name__ == "__main__":
    main()
