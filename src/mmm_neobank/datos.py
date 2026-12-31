"""Columns used by the model and access to the modelling table."""
import duckdb
import pandas as pd

DB_PATH = "02_datos/04_Caches/mmm.duckdb"  # relative to the project root
SEED = 42

TARGET = "kyc_completed"
BRAND = "google_brand_spend"
CHANNELS = [
    "google_brand_spend", "google_generic_spend", "google_uac_spend", "meta_spend",
    "apple_search_spend", "tiktok_spend", "tv_grp", "ooh_spend",
]
# Always on and almost flat: the data can barely inform them, so they get a tighter prior.
BRAND_LIKE = ["google_brand_spend", "apple_search_spend"]
CONTROLS = [
    "trend", "is_xmas", "covid_digital_dummy", "ukraine_shock_dummy",
    "competitor_campaign", "regulatory_update_dummy", "ecb_hike_dummy",
]
X_COLS = ["week_start"] + CHANNELS + CONTROLS


def load_mart(db_path: str = DB_PATH) -> pd.DataFrame:
    """Read the weekly modelling table built by dbt and add `trend` (0 to 1).

    PyMC-Marketing scales the target and the channels, but not the controls (DEC-012).
    """
    con = duckdb.connect(db_path, read_only=True)
    try:
        df = con.sql("select * from mart_mmm__weekly order by week_start").df()
    finally:
        con.close()
    df["trend"] = df["time_index"] / df["time_index"].max()
    return df


def split_holdout(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (training weeks, holdout weeks). The holdout is the last 13 weeks (DEC-010)."""
    train = df[~df["is_holdout"]].reset_index(drop=True)
    holdout = df[df["is_holdout"]].reset_index(drop=True)
    return train, holdout
