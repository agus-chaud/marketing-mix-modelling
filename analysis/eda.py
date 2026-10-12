"""Exploratory data analysis for the MMM (read-only over the DuckDB warehouse).

Each block answers one business question and saves its figures to 06_resultados/eda/figs/.
Usage (from the project root):
    python analysis/eda.py --block q1
"""
import argparse
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

DB_PATH = "02_datos/04_Caches/mmm.duckdb"
SQL_DIR = Path("analysis/sql/eda")
FIG_DIR = Path("06_resultados/eda/figs")
TARGET = "kyc_completed"

sns.set_theme(style="ticks", rc={"axes.spines.right": False, "axes.spines.top": False})


def query(name: str) -> pd.DataFrame:
    """Run a saved SQL file in read-only mode and return a DataFrame."""
    con = duckdb.connect(DB_PATH, read_only=True)
    try:
        return con.sql((SQL_DIR / name).read_text(encoding="utf-8")).df()
    finally:
        con.close()


def save(fig_id: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / f"{fig_id}.png"
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"figure saved: {path}")


def block_q1() -> None:
    """Q1: how do weekly sign-ups evolve (trend, seasonality, events)?"""
    weekly = query("01_q1_kpi_weekly.sql")
    by_year = query("02_q1_kpi_by_year.sql")
    by_event = query("03_q1_kpi_by_event.sql")
    print(by_year.to_string(index=False))
    print()
    print(by_event.to_string(index=False))

    events = {
        "covid_digital_dummy": "COVID digital wave",
        "competitor_campaign": "Competitor campaign",
        "ukraine_shock_dummy": "Ukraine shock",
        "is_xmas": "Christmas",
    }
    colors = sns.color_palette("viridis", len(events))

    fig, ax = plt.subplots(figsize=(12, 4.5))
    ax.plot(weekly["week_start"], weekly[TARGET], color="0.6", linewidth=1, label="Weekly sign-ups")
    ax.plot(weekly["week_start"], weekly["kyc_ma8"], color="black", linewidth=2, label="8-week moving average")
    for (col, label), color in zip(events.items(), colors):
        weeks = weekly.loc[weekly[col] == 1, "week_start"]
        for i, w in enumerate(weeks):
            ax.axvspan(w, w + pd.Timedelta(days=7), color=color, alpha=0.25, label=label if i == 0 else None)
    psd2 = weekly.loc[weekly["regulatory_update_dummy"] == 1, "week_start"].min()
    ax.axvline(psd2, color="red", linestyle="--", linewidth=1, label="PSD2 enforcement (permanent)")
    ax.set_title("Q1 - Weekly completed KYC with events")
    ax.set_xlabel("Week")
    ax.set_ylabel("kyc_completed")
    ax.legend(loc="upper left", fontsize=8, ncol=2)
    save("Q1_kpi_weekly_events")


def block_q2() -> None:
    """Q2: when is each channel on or off, and how much does it vary?"""
    activity = query("04_q2_media_activity.sql")
    weekly = query("05_q2_media_weekly.sql")
    print(activity.to_string(index=False))

    channels = activity["channel"].tolist()
    fig, axes = plt.subplots(len(channels), 1, figsize=(12, 1.6 * len(channels)), sharex=True)
    color = sns.color_palette("viridis", 1)[0]
    for ax, channel in zip(axes, channels):
        series = weekly[weekly["channel"] == channel]
        ax.fill_between(series["week_start"], series["spend"], color=color, alpha=0.6)
        unit = "GRP" if channel == "tv_grp" else "EUR"
        ax.set_ylabel(f"{channel} ({unit})", rotation=0, ha="right", va="center", fontsize=8)
        ax.tick_params(axis="y", labelsize=7)
    axes[0].set_title("Q2 - Weekly media activity by channel")
    axes[-1].set_xlabel("Week")
    save("Q2_media_flighting")

    budget = activity.dropna(subset=["pct_of_eur_budget"]).sort_values("pct_of_eur_budget")
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.barplot(data=budget, x="pct_of_eur_budget", y="channel", hue="channel", legend=False, palette="viridis", ax=ax)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f%%", fontsize=8, padding=2)
    ax.set_title("Q2 - Share of EUR media budget (TV excluded: measured in GRPs)")
    ax.set_xlabel("% of total EUR spend, 2021-2022")
    ax.set_ylabel("")
    save("Q2_budget_share")


def block_q3() -> None:
    """Q3: do channels move together (multicollinearity) or with the time trend?"""
    pairs = query("06_q3_media_correlation.sql")
    order = ["time_trend", "google_brand_spend", "apple_search_spend", "google_generic_spend",
             "meta_spend", "google_uac_spend", "ooh_spend", "tiktok_spend", "tv_grp"]
    matrix = pairs.pivot(index="var_a", columns="var_b", values="pearson_r").loc[order, order]

    off_diagonal = pairs[pairs["var_a"] < pairs["var_b"]].copy()
    off_diagonal["abs_r"] = off_diagonal["pearson_r"].abs()
    print(off_diagonal.sort_values("abs_r", ascending=False).head(10).to_string(index=False))

    fig, ax = plt.subplots(figsize=(9, 7.5))
    sns.heatmap(matrix, annot=True, fmt=".2f", cmap="vlag", vmin=-1, vmax=1, center=0,
                square=True, cbar_kws={"label": "Pearson r"}, ax=ax)
    ax.set_title("Q3 - Correlation between media channels and the time trend")
    ax.set_xlabel("")
    ax.set_ylabel("")
    save("Q3_media_correlation")


def block_q4() -> None:
    """Q4: how does the KPI relate to current and past spend, and to the controls?"""
    lags = query("07_q4_kpi_media_lags.sql")
    controls = query("08_q4_kpi_controls.sql")
    wide = lags.pivot(index="channel", columns="lag_weeks", values="r_detrended")
    print("Detrended KPI vs spend k weeks earlier:")
    print(wide.to_string())
    print()
    print("Raw vs detrended at lag 0:")
    print(lags[lags["lag_weeks"] == 0][["channel", "r_raw", "r_detrended"]].to_string(index=False))
    print()
    print(controls.to_string(index=False))

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.lineplot(data=lags, x="lag_weeks", y="r_detrended", hue="channel", marker="o", palette="viridis", ax=ax)
    ax.axhline(0, color="0.5", linewidth=0.8)
    ax.set_xticks(range(5))
    ax.set_title("Q4 - Correlation of detrended sign-ups with spend k weeks earlier")
    ax.set_xlabel("Lag (weeks between spend and sign-ups)")
    ax.set_ylabel("Pearson r (detrended KPI)")
    ax.legend(fontsize=8, bbox_to_anchor=(1.01, 1), loc="upper left")
    save("Q4_kpi_media_lags")


def block_q5() -> None:
    """Q5: is referral_count a cause of sign-ups or just a proxy of growth?"""
    lead_lag = query("09_q5_referral_lead_lag.sql")
    weekly = query("10_q5_referral_weekly.sql")
    print(lead_lag.to_string(index=False))

    colors = sns.color_palette("viridis", 2)
    fig, ax = plt.subplots(figsize=(12, 4.5))
    ax.plot(weekly["week_start"], weekly["signups_index"], color=colors[0], linewidth=1, label="Sign-ups (index, mean = 100)")
    ax.plot(weekly["week_start"], weekly["referrals_index"], color=colors[1], linewidth=2, label="Referrals (index, mean = 100)")
    ax.set_title("Q5 - Referrals follow the growth trend, not the weekly ups and downs of sign-ups")
    ax.set_xlabel("Week")
    ax.set_ylabel("Index (mean = 100)")
    ax.legend(loc="upper left", fontsize=9)
    save("Q5_referral_vs_signups")


BLOCKS = {"q1": block_q1, "q2": block_q2, "q3": block_q3, "q4": block_q4, "q5": block_q5}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--block", required=True, choices=BLOCKS)
    BLOCKS[parser.parse_args().block]()
