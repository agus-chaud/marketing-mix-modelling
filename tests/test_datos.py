"""The modelling table and the columns the model may see."""
from mmm_neobank.datos import CHANNELS, CONTROLS, TARGET, X_COLS, load_mart, split_holdout


def test_holdout_is_the_last_quarter():
    train, holdout = split_holdout(load_mart())
    assert (len(train), len(holdout)) == (91, 13)
    assert train["week_start"].max() < holdout["week_start"].min()


def test_trend_goes_from_zero_to_one():
    trend = load_mart()["trend"]
    assert trend.min() == 0 and trend.max() == 1


def test_consequences_of_the_target_are_not_inputs():
    # DEC-009 and DEC-012: these happen after a sign-up, or copy its trend.
    forbidden = {TARGET, "first_deposit", "mau_delta", "referral_count", "app_store_rank"}
    assert forbidden.isdisjoint(X_COLS)
    assert set(CHANNELS).isdisjoint(CONTROLS)
