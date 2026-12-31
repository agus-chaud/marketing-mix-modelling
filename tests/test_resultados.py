"""The headline numbers of the README, recomputed from the versioned tables and the true curves."""
import numpy as np
import pandas as pd
import pytest

from mmm_neobank.verdad import true_contribution, true_steady_kyc


@pytest.fixture
def plan():
    return pd.read_csv("06_resultados/presupuesto/T9_recommendation.csv", index_col=0)


def test_constant_spend_is_not_changed_by_adstock(lab):
    # Weights add up to 1: after 9 weeks of constant spend, adstocked spend equals spend.
    series = true_contribution(lab, "meta_spend", np.full(20, 30_000.0))
    assert series[-1] == pytest.approx(true_steady_kyc(lab, "meta_spend", 30_000.0))
    assert series[0] < series[-1]


def test_recommendation_respects_budget_and_limits(plan):
    assert plan["recommended"].sum() == pytest.approx(plan["current"].sum())
    assert (plan["recommended"] / plan["current"]).between(0.7 - 1e-9, 1.3 + 1e-9).all()


def test_real_gain_of_the_recommendation(lab, plan):
    gain = sum(true_steady_kyc(lab, ch, row["recommended"]) - true_steady_kyc(lab, ch, row["current"])
               for ch, row in plan.iterrows())
    assert gain == pytest.approx(227, abs=1)


def test_error_per_channel_of_both_models(lab):
    estimates = pd.read_csv("06_resultados/calibracion/T8_contribution_by_channel.csv")
    truth = {ch: true_contribution(lab, ch, spend).sum() for ch, spend in lab["S"]["media"].items()}
    error = (estimates["mean"] / estimates["channel"].map(truth) - 1).abs()
    by_model = error.groupby(estimates["model"]).mean()
    assert by_model["base"] == pytest.approx(0.45, abs=0.005)
    assert by_model["calibrated"] == pytest.approx(0.59, abs=0.005)
