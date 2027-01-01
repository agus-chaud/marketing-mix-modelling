"""Chart at the top of the README: the recommended budget change per channel.

Usage (from any folder):
    python 04_scripts/grafico_readme.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "06_resultados/presupuesto"
OUT = ROOT / "docs/img/plan_presupuesto.png"
NAMES = {"google_brand_spend": "Google (marca)", "google_generic_spend": "Google (genérico)",
         "google_uac_spend": "Google (apps)", "meta_spend": "Meta", "apple_search_spend": "Apple Search",
         "tiktok_spend": "TikTok", "ooh_spend": "Vía pública"}
UP, DOWN, INK, MUTED = "#257de0", "#f47230", "#191919", "#666666"


def main() -> None:
    plan = pd.read_csv(RESULTS / "T9_recommendation.csv", index_col=0).sort_values("change_eur")
    gain = pd.read_csv(RESULTS / "T9_gain_summary.csv", index_col=0).loc["true_gain", "kyc_per_week"]
    change = plan["change_eur"] / 1000

    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.barh(range(len(plan)), change, height=0.55, color=[UP if c > 0 else DOWN for c in change])
    for i, value in enumerate(change):
        ax.text(value + (0.3 if value > 0 else -0.3), i, f"{value:+.1f}".replace(".", ","), va="center",
                ha="left" if value > 0 else "right", fontsize=11, color=INK)
    ax.axvline(0, color=MUTED, lw=1)
    ax.set_yticks(range(len(plan)), [NAMES[c] for c in plan.index], fontsize=11, color=INK)
    ax.set_xlim(-20, 10)
    ax.xaxis.set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.spines[:].set_visible(False)
    fig.text(0.02, 0.94, f"Mismo presupuesto, {gain:.0f} clientes nuevos más por semana", fontsize=16,
             weight="bold", color=INK)
    fig.text(0.02, 0.875, "Cambio de gasto que recomienda el modelo, en miles de euros por semana",
             fontsize=11, color=MUTED)
    fig.subplots_adjust(left=0.19, right=0.98, top=0.84, bottom=0.03)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=160, facecolor="white")


if __name__ == "__main__":
    main()
