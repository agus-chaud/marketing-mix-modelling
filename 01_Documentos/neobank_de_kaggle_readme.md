# Neobank DE — Synthetic MMM Dataset for Parameter Recovery

## What is this?

A synthetic but structurally realistic Marketing Mix Model (MMM) dataset for a generic German neobank (~2M→5M customers), designed for **parameter recovery validation** — a methodology known in the Bayesian MMM literature as *"testing parameter recovery from the data generating process"* (Jin et al., 2017; Orduz, 2024).

The dataset is fully compatible with **Google Meridian** and **PyMC-Marketing**.

---

## The core idea

Most public MMM datasets have no ground truth. You fit a model, get ROAS estimates, and have no way to know if they are correct.

This dataset is different: **I built the data from known parameters.** I know the true ROAS of every channel, the true adstock decay, the true Hill saturation curve. The ground truth is sealed in `neobank_de_ground_truth.json`.

**The challenge:** fit your model on `neobank_de_mmm_104w.csv` without looking at the ground truth. Then open the JSON and compare. Did your model recover the correct ROI ranking? The right contribution shares? The structural break?

This is what practitioners call a **parameter recovery exercise** — the only rigorous way to validate an MMM before trusting it on real data.

---

## Files

| File | Description |
|------|-------------|
| `neobank_de_mmm_104w.csv` | 104 weekly observations, 30 columns. **This is your input.** |
| `neobank_de_ground_truth.json` | Seeded true parameters. **Do not open before fitting.** |
| `neobank_de_glossary.md` | Full data dictionary, variable descriptions, caveats |
| `neobank_de_dgp.py` | The data generating process — fully documented Python code |

---

## Dataset at a glance

- **Period:** 2021-01-04 → 2022-12-26 (104 weeks)
- **Market:** Germany (DE), single national market
- **KPI:** `kyc_completed` (primary), `first_deposit`, `mau_delta`
- **Media channels:** 8 (Google Brand/Generic/UAC, Meta, Apple Search, TikTok, TV, OOH)
- **Controls:** ECB rate, GfK confidence, DAX return, temperature, Google Trends, competitor event, banking crisis (SVB), regulatory structural break
- **Noise:** lognormal σ=0.12, CV(KYC) ≈ 17%
- **Baseline share:** ~41% · **Media share:** ~38%
- **Max VIF among media channels:** 1.27

---

## Key features

**1. Realistic macro calibration**
ECB deposit rate trajectory (2.0%→4.0%→3.25%), GfK consumer confidence, DAX weekly returns, and German seasonal temperature are calibrated to approximate real 2023–2024 DE trajectories. Not actual data, but statistically realistic.

**2. Neobank-specific events**
- SVB banking crisis (March 2023): positive KYC spike — flight to digital
- ECB rate peak (Jul–Dec 2023): savings product appeal
- Competitor campaign (Oct 2023): negative acquisition effect
- regulatory structural break (Apr 2024): permanent baseline shift — your model must include it

**3. Endogeneity trap**
`referral_count` is semi-endogenous: driven by lagged customer base, not by marketing. True causal beta ≈ 2.0 (near zero). A naive model will over-credit referral and understate paid ROAS. Run with and without `referral_count` as a control — the delta quantifies the bias.

**4. Decorrelated media flighting**
Channels have intentionally distinct on/off patterns and a mid-dataset budget reallocation (weeks 35–45 and 75–85) to enable channel-level identification. Max pairwise |r| = 0.38.

**5. Full KYC funnel**
Three KPI levels with independent noise: KYC completion → first deposit (55–65% conversion) → MAU delta (with churn dynamics).

---

## Suggested experiments

```
1. Baseline recovery        → Does your model estimate ~41% baseline share?
2. ROI ranking              → True order: TikTok > UAC > OOH ≈ Apple ≈ Meta > Brand > Generic
3. Structural break         → Include/exclude bafin_break_dummy — how does baseline change?
4. Endogeneity trap         → Run A (no referral) vs Run B (with referral) — ROAS delta?
5. Prior sensitivity        → Flat vs informative priors — which recovers ROI ranking?
6. Framework comparison     → Meridian vs PyMC-Marketing — which performs better here?
7. Adstock identification   → Can you distinguish Brand (α=0.35) from TV (α=0.88)?
```

---

## DGP functional form

```python
# Adstock: normalized geometric, lag L=8
adstock(x; alpha) = Σ_{l=0}^{8} w_l * x_{t-l},  w_l = alpha^l / Σ alpha^j

# Hill saturation
hill(z; ec, slope) = z^slope / (z^slope + ec^slope)
  where z = adstock(x) / mean(adstock(x))

# Contribution
contribution_ch = beta_ch × hill(adstock(spend_ch))

# KPI
KPI_t = (baseline_t + seasonality_t + events_t + controls_t + Σ contribution_ch_t) × ε_t
  where ε_t ~ LogNormal(0, 0.12)
```

---

## Methodology note

This dataset implements what the MMM literature calls a **"simulation study"** or **"parameter recovery exercise"**:

> *"With simulation we can generate a synthetic dataset, use our model to estimate causal effects and compare our estimates to the ground truth. This allows us to test our model in a way that isn't possible with observational data."*
> — Jin et al. (2017), *Bayesian Methods for Media Mix Modeling with Carryover and Shape Effects*

To my knowledge, this is the first public MMM parameter recovery dataset specifically designed for the **neobank / fintech sector** with neobank-specific KPIs, controls, and event structure.

---

## Limitations

- Macro variables are calibrated approximations, not actual ECB/GfK/DAX data
- KYC volumes are illustrative — not benchmarked against any real company
- Single-geo — Meridian's geo-hierarchy cannot be tested without the multi-geo version
- Clean DGP — no creative fatigue, competitive interaction, or cross-channel synergies

---

## Author

**Paolo Baldriga** · Interim CMO & AI/Analytics Executive  
Author of [Beyond the Algorithm](https://www.linkedin.com/newsletters/beyond-the-algorithm) newsletter  
Chief AI, Product & Marketing Officer · University lecturer (AI & Marketing, Parma / Fresenius)

---

*If you use this dataset in a notebook, blog post, or paper, a citation or tag would be appreciated.*
