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


# --- Power: how often would an experiment detect the true effect? ---------------------------------
# Each function repeats one design with new noise. Returns (effect, sd) per repetition, in KYC/week.

NOISE_SIGMA = 0.12  # weekly lognormal noise of the generator


def _noise(rng, sigma: float, shape) -> np.ndarray:
    return rng.lognormal(-0.5 * sigma**2, sigma, shape)


def _simulated_world(weeks: int, brand_on: np.ndarray):
    """Data without noise. brand_on says, for each new week, if Brand is on (1) or off (0)."""
    from .verdad import run_lab, true_contribution

    lab, _ = run_lab(new_weeks=weeks)
    before = lab["S"]["df"].assign(time_index=np.arange(104))
    during = lab["out"].assign(time_index=np.arange(104, 104 + weeks))
    history = lab["S"]["media"][BRAND]

    def brand(new_spend):
        return true_contribution(lab, BRAND, np.concatenate([history, new_spend]))[104:]

    signal_dark = lab["signal"]  # Brand off all the time
    signal_on = signal_dark + brand(lab["BRAND_ON"]) - brand(np.zeros(weeks))
    signal = signal_dark + brand(lab["BRAND_ON"] * brand_on) - brand(np.zeros(weeks))
    return before, during, lab["S"]["signal"], signal, signal_on


def _measured_weeks(brand_on: np.ndarray) -> np.ndarray:
    """Weeks used to measure: all but the first one after each change (carry-over)."""
    previous = np.concatenate([[1], brand_on[:-1]])
    return brand_on == previous


def go_dark_power(weeks: int, repetitions: int, rng) -> tuple[np.ndarray, float]:
    """Brand off for all the weeks, measured as in notebook 04. Returns (results, true effect)."""
    brand_on = np.zeros(weeks)
    before, during, signal_before, signal, signal_on = _simulated_world(weeks, brand_on)
    results = []
    for _ in range(repetitions):
        old = before.assign(**{TARGET: signal_before * _noise(rng, NOISE_SIGMA, len(before))})
        new = during.assign(**{TARGET: signal * _noise(rng, NOISE_SIGMA, weeks)})
        results.append(go_dark_effect(old, new))
    return np.array(results), float((signal_on - signal)[1:].mean())


def on_off_power(weeks: int, repetitions: int, rng, block: int = 4) -> tuple[np.ndarray, float]:
    """Brand off and on in blocks of 4 weeks, starting off. One regression with an "off" variable."""
    brand_on = (np.arange(weeks) // block % 2).astype(float)
    before, during, signal_before, signal, signal_on = _simulated_world(weeks, brand_on)
    use = np.concatenate([np.ones(len(before), dtype=bool), _measured_weeks(brand_on)])
    off = np.concatenate([np.zeros(len(before)), 1 - brand_on])
    X = np.column_stack([np.vstack([design_matrix(before, before), design_matrix(during, before)]), off])[use]
    full_signal = np.concatenate([signal_before, signal])
    results = []
    for _ in range(repetitions):
        kyc = full_signal * _noise(rng, NOISE_SIGMA, len(full_signal))
        scale = kyc[:len(before)].max()
        mean, cov, _ = bayesian_regression(X, kyc[use] / scale)
        results.append((-mean[-1] * scale, np.sqrt(cov[-1, -1]) * scale))
    measured_off = _measured_weeks(brand_on) & (brand_on == 0)
    return np.array(results), float((signal_on - signal)[measured_off].mean())


def regions_power(weeks: int, repetitions: int, rng, common_share: float,
                  regions: int = 16, weeks_before: int = 52) -> tuple[np.ndarray, float]:
    """Brand off in half of the regions. common_share = part of the noise variance shared by all.

    Assumption: equal regions, same seasonality, and the national noise stays at 12%.
    """
    _, _, signal_before, signal_dark, signal_on = _simulated_world(weeks, np.zeros(weeks))
    on = np.concatenate([signal_before[-weeks_before:], signal_on]) / regions
    dark = np.concatenate([signal_before[-weeks_before:], signal_dark]) / regions
    half = regions // 2
    sigma_common = NOISE_SIGMA * np.sqrt(common_share)
    sigma_own = NOISE_SIGMA * np.sqrt((1 - common_share) * regions)
    results = []
    for _ in range(repetitions):
        common = _noise(rng, sigma_common, len(on))
        treated = (dark * common * _noise(rng, sigma_own, (half, len(on)))).sum(axis=0)
        control = (on * common * _noise(rng, sigma_own, (half, len(on)))).sum(axis=0)
        gap = 2 * (control - treated)  # times 2: only half of the country is dark
        pre, test = gap[:weeks_before], gap[weeks_before + 1:]
        sd = pre.std(ddof=1) * np.sqrt(1 / len(pre) + 1 / len(test))
        results.append((test.mean() - pre.mean(), sd))
    return np.array(results), float((signal_on - signal_dark)[1:].mean())


def summarize_power(results: np.ndarray, true_effect: float) -> dict:
    """Power, bias and spread of a design. Detection: the 90% interval is above zero."""
    effect, sd = results.T
    detected = effect - 1.645 * sd > 0
    return {
        "true_effect": true_effect,
        "mean_estimate": effect.mean(),
        "bias": effect.mean() - true_effect,
        "sd_estimate": effect.std(),
        "power": detected.mean(),
        "mean_if_detected": effect[detected].mean(),
        "coverage_90": np.mean(np.abs(effect - true_effect) < 1.645 * sd),
    }
