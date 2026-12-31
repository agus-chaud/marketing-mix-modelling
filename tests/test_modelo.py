"""Pieces of the model that can be checked in seconds, without sampling."""
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
import xarray as xr

from mmm_neobank.datos import BRAND, CHANNELS
from mmm_neobank.metricas import error_metrics
from mmm_neobank.modelo import build_mmm, build_model_config, model_weekly_kyc


def test_only_brand_like_channels_get_the_tight_prior():
    sigmas = dict(zip(CHANNELS, build_model_config()["saturation_beta"].parameters["sigma"]))
    assert {ch for ch, s in sigmas.items() if s == 0.1} == {"google_brand_spend", "apple_search_spend"}
    assert set(sigmas.values()) == {0.1, 0.25}


def test_model_uses_every_channel_and_eight_weeks_of_adstock():
    mmm = build_mmm()
    assert list(mmm.channel_columns) == CHANNELS
    assert mmm.adstock.l_max == 8


@pytest.fixture
def fake_fit():
    """A fitted model with one known draw: beta = 0.5, lam = 2, best week = 1,000 KYC, max spend = 100."""
    coords = {"chain": [0], "draw": [0], "channel": [BRAND]}
    dims = ["chain", "draw", "channel"]
    posterior = xr.Dataset({"saturation_lam": (dims, [[[2.0]]]), "saturation_beta": (dims, [[[0.5]]])}, coords=coords)
    scalers = {"_channel": xr.DataArray([100.0], dims="channel", coords={"channel": [BRAND]}),
               "_target": xr.DataArray(1000.0)}
    return SimpleNamespace(scalers=scalers), SimpleNamespace(posterior=posterior)


def test_no_spend_brings_no_kyc_and_returns_diminish(fake_fit):
    at = {x: model_weekly_kyc(*fake_fit, pd.Series({BRAND: x})).item() for x in (0.0, 50.0, 100.0)}
    assert at[0.0] == 0
    assert at[100.0] == pytest.approx(500 * np.tanh(1))  # logistic curve = beta * tanh(lam * x / 2)
    assert at[50.0] - at[0.0] > at[100.0] - at[50.0]


def test_error_metrics_on_a_known_case():
    band = np.array([[90.0, 90.0], [110.0, 180.0], [120.0, 190.0]])
    metrics = error_metrics([100, 200], band)
    assert metrics["MAPE"] == pytest.approx(0.10)
    assert metrics["R2"] == pytest.approx(0.90)
    assert metrics["coverage_94"] == 0.5
