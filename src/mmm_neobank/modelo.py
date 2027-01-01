"""Model specification, fitting and diagnostics. The reasons behind each choice are in DEC-012."""
import arviz as az
import numpy as np
import pandas as pd
import xarray as xr
from pymc_extras.prior import Prior
from pymc_marketing.mmm import MMM, GeometricAdstock, LogisticSaturation

from .datos import BRAND_LIKE, CHANNELS, CONTROLS, SEED, TARGET

SIGMA_BRAND, SIGMA_OTHER = 0.1, 0.25
SAMPLER_KWARGS = dict(chains=4, tune=1000, draws=1000, target_accept=0.99, random_seed=SEED, progressbar=False)
DIAG_VARS = ["intercept_contribution", "adstock_alpha", "saturation_lam", "saturation_beta",
             "gamma_control", "gamma_fourier", "y_sigma"]


def build_model_config(sigma_brand: float = SIGMA_BRAND, sigma_other: float = SIGMA_OTHER) -> dict:
    """Priors. Scale: 1 = best week of the data being fitted (the target is max-scaled)."""
    sigmas = [sigma_brand if ch in BRAND_LIKE else sigma_other for ch in CHANNELS]
    return {
        "intercept": Prior("Normal", mu=0.5, sigma=0.2),
        "saturation_beta": Prior("HalfNormal", sigma=sigmas, dims="channel"),
        "gamma_control": Prior("Normal", mu=0, sigma=0.5, dims="control"),
        "gamma_fourier": Prior("Laplace", mu=0, b=0.2, dims="fourier_mode"),
        "likelihood": Prior("Normal", sigma=Prior("HalfNormal", sigma=0.2), dims="date"),
    }


def build_mmm(model_config: dict | None = None) -> MMM:
    """Baseline MMM, not fitted yet. Pass another model_config to try different priors."""
    return MMM(
        date_column="week_start",
        target_column=TARGET,
        channel_columns=CHANNELS,
        control_columns=CONTROLS,
        adstock=GeometricAdstock(l_max=8),
        saturation=LogisticSaturation(),
        yearly_seasonality=2,
        model_config=build_model_config() if model_config is None else model_config,
    )


def fit_mmm(X: pd.DataFrame, y: pd.Series, lift_table: pd.DataFrame | None = None,
            model_config: dict | None = None, **sampler_kwargs):
    """Fit the MMM, calibrated with lift_table if given. Returns (mmm, idata).

    The order matters: the lift test is added to a built model, and fit() reuses that model.
    """
    mmm = build_mmm(model_config)
    mmm.build_model(X, y)
    if lift_table is not None:
        mmm.add_lift_test_measurements(lift_table)
    idata = mmm.fit(X, y, **{**SAMPLER_KWARGS, **sampler_kwargs})
    return mmm, idata


def target_scale(mmm: MMM) -> float:
    """KYC completions that equal 1 in the model scale."""
    return float(mmm.scalers["_target"].values)


def convergence_report(idata) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (summary per parameter, table with the four convergence checks)."""
    summary = az.summary(idata, var_names=DIAG_VARS)
    values = {
        "max r-hat": summary["r_hat"].astype(float).max(),
        "min ESS bulk": summary["ess_bulk"].astype(float).min(),
        "min ESS tail": summary["ess_tail"].astype(float).min(),
        "divergences": int(idata.sample_stats["diverging"].sum()),
    }
    checks = pd.DataFrame({"metric": list(values), "value": list(values.values()),
                           "threshold": ["< 1.01", "> 400", "> 400", "= 0"]})
    checks["ok"] = [values["max r-hat"] < 1.01, values["min ESS bulk"] > 400,
                    values["min ESS tail"] > 400, values["divergences"] == 0]
    return summary, checks


def model_weekly_kyc(mmm: MMM, idata, spend: pd.Series) -> xr.DataArray:
    """KYC per week that each channel brings at a constant weekly spend (index = channel).

    Returns one value per posterior draw (dims: channel, sample). With constant spend the
    normalized adstock equals the spend, so only the saturation curve matters.
    """
    post = idata.posterior
    lam = post["saturation_lam"].stack(sample=("chain", "draw")).sel(channel=spend.index)
    beta = post["saturation_beta"].stack(sample=("chain", "draw")).sel(channel=spend.index)
    x = xr.DataArray(spend.values, dims=["channel"], coords={"channel": spend.index})
    x = x / mmm.scalers["_channel"].sel(channel=spend.index)
    curve = beta * (1 - np.exp(-lam * x)) / (1 + np.exp(-lam * x))
    return curve * target_scale(mmm)
