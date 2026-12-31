"""The fast regression and the simulated datasets."""
import numpy as np
import pandas as pd
import pytest

from mmm_neobank.datos import CHANNELS, load_mart
from mmm_neobank.experimento import go_dark_effect
from mmm_neobank.verdad import run_lab, true_contribution


def test_fast_regression_matches_notebook_04():
    during = pd.read_csv("02_datos/01_Originales/experimento_brand_off_2023.csv")
    during["time_index"] = np.arange(104, 112)
    effect, sd = go_dark_effect(load_mart(), during)
    assert effect == pytest.approx(4542, rel=0.03)  # MCMC result, DEC-014
    assert sd == pytest.approx(1463, rel=0.03)


def test_another_seed_changes_the_data_but_not_the_truth(lab):
    other, _ = run_lab(seed=9001)
    assert (other["S"]["df"]["kyc_completed"] != lab["S"]["df"]["kyc_completed"]).any()
    for ch in CHANNELS:
        totals = [true_contribution(world, ch, world["S"]["media"][ch]).sum() for world in (lab, other)]
        assert totals[0] == pytest.approx(totals[1])
