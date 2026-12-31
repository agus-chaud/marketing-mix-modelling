"""Prediction error and contribution per channel, in KYC completions."""
import numpy as np
import pandas as pd

from .datos import SEED
from .modelo import target_scale


def predictive_band(mmm, X: pd.DataFrame, **kwargs) -> np.ndarray:
    """Predicted KYC per week. Rows: 3rd percentile, median and 97th percentile (94% band)."""
    kwargs = {"extend_idata": False, **kwargs}
    pp = mmm.sample_posterior_predictive(X, combined=True, random_seed=SEED, progressbar=False, **kwargs)
    return pp["y"].quantile([0.03, 0.5, 0.97], dim="sample").values * target_scale(mmm)


def error_metrics(y_true, band: np.ndarray) -> dict:
    """MAPE and R2 of the median, and share of weeks inside the band."""
    y_true = np.asarray(y_true, dtype=float)
    low, median, high = band
    return {
        "MAPE": np.mean(np.abs(median - y_true) / y_true),
        "R2": 1 - np.sum((y_true - median) ** 2) / np.sum((y_true - y_true.mean()) ** 2),
        "coverage_94": np.mean((y_true >= low) & (y_true <= high)),
    }


def contribution_table(mmm, idata, total_kyc: float) -> pd.DataFrame:
    """KYC attributed to each channel over the fitted weeks: mean and 90% interval."""
    total = (idata.posterior["channel_contribution"] * target_scale(mmm)).sum("date")
    out = pd.DataFrame({
        "mean": total.mean(("chain", "draw")).to_series(),
        "q05": total.quantile(0.05, dim=("chain", "draw")).to_series(),
        "q95": total.quantile(0.95, dim=("chain", "draw")).to_series(),
    })
    out["share_of_kpi"] = out["mean"] / total_kyc
    return out
