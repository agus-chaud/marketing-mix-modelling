"""Effect of switching Brand off, with a fast version of the regression in notebook 04.

Same variables and priors as the notebook. The posterior is computed with a formula instead of
MCMC, which takes milliseconds and allows repeating an experiment thousands of times.
"""
import numpy as np
import pandas as pd

from .datos import BRAND, CHANNELS, TARGET

EVENTS = ["is_xmas", "is_january", "covid_digital_dummy", "ukraine_shock_dummy",
          "competitor_campaign", "regulatory_update_dummy", "ecb_hike_dummy"]
OTHER_CHANNELS = [ch for ch in CHANNELS if ch != BRAND]
PRIOR_SD = 0.3


def design_matrix(data: pd.DataFrame, reference: pd.DataFrame) -> np.ndarray:
    """Intercept, trend, seasonality, events and spend of the other channels (scaled by `reference`)."""
    t = data["time_index"].to_numpy(dtype=float)
    columns = [np.ones(len(data)), t / 103, data["sin52"], data["cos52"],
               np.sin(4 * np.pi * t / 52), np.cos(4 * np.pi * t / 52)]
    columns += [data[c] for c in EVENTS]
    columns += [data[c] / reference[c].max() for c in OTHER_CHANNELS]
    return np.column_stack(columns).astype(float)


def bayesian_regression(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    """Posterior mean and covariance of the coefficients, and residual sd.

    Priors: intercept Normal(0.6, 0.3), the rest Normal(0, 0.3). The residual sd is estimated
    from the data and then treated as known, so intervals are slightly narrower than with MCMC.
    """
    prior_mean = np.zeros(X.shape[1])
    prior_mean[0] = 0.6
    prior_precision = np.eye(X.shape[1]) / PRIOR_SD**2
    sigma = 0.1
    for _ in range(30):
        cov = np.linalg.inv(X.T @ X / sigma**2 + prior_precision)
        mean = cov @ (X.T @ y / sigma**2 + prior_precision @ prior_mean)
        used = np.trace(cov @ X.T @ X) / sigma**2  # effective number of parameters
        sigma = np.sqrt(np.sum((y - X @ mean) ** 2) / (len(y) - used))
    return mean, cov, sigma


def go_dark_effect(before: pd.DataFrame, during: pd.DataFrame) -> tuple[float, float]:
    """KYC lost per week because Brand is off: mean and sd. Skips the first week (carry-over)."""
    scale = before[TARGET].max()
    mean, cov, sigma = bayesian_regression(design_matrix(before, before), before[TARGET].to_numpy() / scale)
    X_new = design_matrix(during, before)[1:]
    observed = during[TARGET].to_numpy(dtype=float)[1:]
    average = X_new.mean(axis=0)
    effect = average @ mean * scale - observed.mean()
    sd = scale * np.sqrt(average @ cov @ average + sigma**2 / len(observed))
    return float(effect), float(sd)
