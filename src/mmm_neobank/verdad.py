"""True channel curves, taken from the blind lab script (DEC-013).

Only for grading a model that is already fitted: looking earlier biases the priors.
"""
import contextlib
import io
import tempfile
from pathlib import Path

import numpy as np

LAB = Path("99_otros/ground_truth_SELLADO/laboratorio/lab_brand_go_dark.py")
_OUT_LINE = 'OUT = os.path.join(ROOT, "02_datos", "01_Originales", "experimento_brand_off_2023.csv")'
_BRAND_LINE = 'media_new["google_brand_spend"] = np.zeros(NEW)'
_SEED_LINE = "rng = np.random.default_rng(2024)"
_NEW_SEED_LINE = "rng2 = np.random.default_rng(EXT_SEED)"
_RESULT_LINE = "kyc=kyc, controls=controls, referral=referral, N=N)"
_WEEKS_LINE = "\nNEW = 8\n"


def run_lab(seed: int | None = None, new_weeks: int = 8) -> tuple[dict, str]:
    """Run the lab script in memory. Returns (its variables, its regeneration check).

    By default it regenerates the project's dataset. With `seed` it creates another dataset of the
    same business: same channel curves and calendar, different spend, controls and noise. The
    check then says "no", as expected. `new_weeks` is the length of the period after week 104.

    The script changes only in memory: the output goes to a temporary file, BRAND_ON keeps the
    spend that Brand would have had without the go-dark, and lab["S"]["signal"] keeps the KYC
    of the first 104 weeks before adding noise.
    """
    changes = {
        _BRAND_LINE: f'BRAND_ON = media_new["google_brand_spend"].copy(); {_BRAND_LINE}',
        _RESULT_LINE: _RESULT_LINE.replace("N=N)", "N=N, signal=signal)"),
    }
    if seed is not None:
        changes[_SEED_LINE] = f"rng = np.random.default_rng([{seed}, 1])"
        changes[_NEW_SEED_LINE] = f"rng2 = np.random.default_rng([{seed}, 2])"
    if new_weeks != 8:
        changes[_WEEKS_LINE] = f"\nNEW = {new_weeks}\n"

    source = LAB.read_text(encoding="utf-8")
    log = io.StringIO()
    lab: dict = {}
    with tempfile.TemporaryDirectory() as tmp:
        changes[_OUT_LINE] = f"OUT = {str(Path(tmp) / 'experiment_copy.csv')!r}"
        for line, new_line in changes.items():
            if source.count(line) != 1:
                raise RuntimeError(f"lab script changed: {line}")
            source = source.replace(line, new_line)
        with contextlib.redirect_stdout(log):
            exec(compile(source, str(LAB), "exec"), lab)
    return lab, log.getvalue().splitlines()[0]


def _hill(z, ec: float, slope: float):
    return z ** slope / (z ** slope + ec ** slope)


def true_contribution(lab: dict, channel: str, spend: np.ndarray) -> np.ndarray:
    """True KYC per week for a weekly spend series: normalized adstock + Hill saturation."""
    alpha, ec, slope, mean_adstock, beta = lab["S"]["norm"][channel]
    return beta * _hill(lab["adstock_full"](spend, alpha) / mean_adstock, ec, slope)


def true_steady_kyc(lab: dict, channel: str, weekly_spend):
    """True KYC per week if weekly_spend (a number or an array of options) is kept constant."""
    _, ec, slope, mean_adstock, beta = lab["S"]["norm"][channel]
    return beta * _hill(weekly_spend / mean_adstock, ec, slope)
