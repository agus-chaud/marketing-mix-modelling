# Neobank DE MMM Dataset — Glossary & Data Dictionary

> **Disclaimer:** This dataset was not inspired by or derived from any specific company's data. All values are synthetic and illustrative.

**Dataset:** `neobank_de_mmm_104w.csv`  
**Ground truth:** `neobank_de_ground_truth.json` *(do not open before fitting your model)*  
**DGP code:** `neobank_de_dgp.py`  
**Period:** 2021-01-04 → 2022-12-26 · 104 weekly observations · Market: Germany (DE)  
**Scenario:** Generic neobank, ~2M→5M DE customers, growing phase  

---

## KPI Variables

| Column | Type | Unit | Description |
|--------|------|------|-------------|
| `kyc_completed` | int | customers/week | **Primary KPI.** Know Your Customer process completions — the final step of account opening, where identity is verified. Proxy for new paying customers. Range: ~13,000–31,000/week. |
| `first_deposit` | int | customers/week | **Secondary KPI.** Customers who made their first deposit within the same week as KYC. Conversion rate ~55–65% of KYC. Has its own independent noise process — not a fixed multiple of kyc_completed. |
| `mau_delta` | int | customers/week | Weekly change in Monthly Active Users. Driven by KYC (inflow) minus churn (~0.7%/week on active base). Useful for lifetime value modelling but endogenous — do not use as a media KPI. |

---

## Media Channels

All spend variables in **EUR/week** except `tv_grp` (Gross Rating Points/week).

| Column | Type | Unit | Description | Typical range |
|--------|------|------|-------------|---------------|
| `google_brand_spend` | int | EUR/week | Branded search (neobank name + variants). Low CPC, high intent, fast adstock decay. | 18k–32k |
| `google_generic_spend` | int | EUR/week | Generic keywords: "konto eröffnen", "girokonto kostenlos", "online banking DE". High volume, competitive, medium intent. | 38k–72k |
| `google_uac_spend` | int | EUR/week | Universal App Campaigns — app install optimization across Search/Play/YouTube. Pulsed flighting (6 weeks on / 3 off). | 0–28k |
| `meta_spend` | int | EUR/week | Facebook + Instagram. Performance creative + retargeting. Pulsed flighting (5 on / 4 off). | 0–60k |
| `apple_search_spend` | int | EUR/week | Apple Search Ads — iOS app install via App Store search. Steady always-on. | 9k–17k |
| `tiktok_spend` | int | EUR/week | TikTok performance campaigns. Emerging channel, high efficiency at low spend. On/off testing pattern. | 0–18k |
| `tv_grp` | float | GRPs/week | National TV. Gross Rating Points — not EUR. Pulsed flights (4 on / 8 off). **Note:** TV GRPs are not EUR-comparable; do not compute ROAS against EUR spend. Scale to EUR-equivalent using an assumed CPP (cost per point) before ROAS calculation, or model separately. | 0–160 |
| `ooh_spend` | int | EUR/week | Out-of-Home (billboards, transit, airport). Quarterly burst pattern (8 on / 4 off). | 0–22k |

### Media design notes
- Channels have **intentionally decorrelated flighting** (distinct on/off patterns, budget reallocations at weeks 35–45 and 75–85) to enable channel-level identification.
- All channels include a growth ramp (~25% spend increase over 2 years, reflecting a scaling neobank).
- VIF among paid EUR channels: max 1.27. Max pairwise |r|: 0.38.

---

## Organic / Semi-Endogenous Channel

| Column | Type | Unit | Description |
|--------|------|------|-------------|
| `referral_count` | int | referrals/week | **Endogeneity trap.** Number of referral invitations sent. Driven primarily by lagged customer base size (past KYC), not by marketing spend. True causal effect on KYC is near-zero (beta ≈ 2.0 KYC/referral). However, referral correlates strongly with KYC because both are driven by the same underlying demand. A naive model will over-credit referral and understate paid media ROAS. Include/exclude this variable as an experiment — the delta in channel ROAS quantifies the endogeneity bias. |

---

## Macro / Exogenous Controls

These variables are calibrated to approximate real German macro trajectories. They are **not actual data** — they are synthetic but statistically realistic.

| Column | Type | Unit | Description | Source basis |
|--------|------|------|-------------|--------------|
| `ecb_deposit_rate_pct` | float | % | ECB deposit facility rate. Stepped function: 2.00% (Jan 2023) → 4.00% (Sep 2023, peak) → 3.25% (Dec 2024, cutting cycle). **Major neobank driver:** higher rates increase appeal of neobank savings products, driving KYC. | Calibrated to real ECB trajectory |
| `gfk_consumer_confidence` | float | index | GfK Consumer Climate index, Germany. Scale: negative values = pessimism. Range in dataset: −39 to −12. Higher (less negative) = higher consumer willingness to adopt new financial products. | Calibrated to real GfK 2023–2024 |
| `dax_weekly_return_pct` | float | % | DAX weekly return. Negative effect on KYC: when markets rise (risk-on), consumers are less urgent about switching to alternative financial products. | Approximate real DAX trajectory |
| `temp_de_avg_celsius` | float | °C | Average weekly temperature Germany. Mild negative effect: warmer weather reduces indoor digital activity and financial product research. Seasonal proxy. Range: −1 to +23°C. | Calibrated to real DE seasonal norms |
| `google_trends_neobank` | float | 0–100 | Google Trends proxy for "neobank konto eröffnen" (neobank account opening). January peak, summer dip. Represents organic search interest — partially exogenous (driven by media and macro), partially endogenous (reflects existing demand). Use with caution as control. | Calibrated pattern |
| `unemployment_de_pct` | float | % | German unemployment rate proxy. Stable ~5.5%, minor seasonal variation. Weak negative effect on KYC in this DGP. | Calibrated to approximate Bundesagentur norms |
| `app_store_rank` | float | rank | App store ranking proxy (1=best). Lower rank = higher organic install volume. Partly driven by media (campaigns improve rank) — semi-endogenous. | Synthetic |

---

## Event / Dummy Variables

| Column | Type | Description |
|--------|------|-------------|
| `is_xmas` | 0/1 | Christmas period: Dec 15 – Jan 7. Positive KYC effect: new year financial resolutions. |
| `is_january` | 0/1 | January (after Jan 7). "New year, new bank" effect. Separate from is_xmas. |
| `is_summer` | 0/1 | July–August. Negative KYC effect: holiday period, reduced digital activity. |
| `covid_digital_dummy` | 0/1 | March 6–27, 2023. SVB collapse and contagion wave. **Positive** effect for neobanks: flight-to-digital, increased interest in account diversification. |
| `ecb_hike_dummy` | 0/1 | July 2023 – December 2023. ECB rate at peak (4.00%). Amplifies ecb_deposit_rate effect. Use as interaction or standalone. |
| `regulatory_update_dummy` | 0/1 | April 1, 2024 onwards. Permanent step-function shift. Represents a regulatory clarification Generic — could represent PSD2 update, MiCA transition, product launch, or market expansion event. that structurally increased the addressable market. **This is a structural break — your model must include it or the baseline will be misspecified.** |
| `competitor_campaign` | 0/1 | October 2–30, 2023. Major competitor acquisition campaign. Negative effect on KYC. |
| `sin52` | float | sin(2π·t/52.18). Annual Fourier term — captures smooth seasonality. Use together with cos52. |
| `cos52` | float | cos(2π·t/52.18). Annual Fourier term. |

---

> **Parámetros verdaderos:** el proceso generador, los ROAS y los adstock reales se movieron a
> `99_otros/ground_truth_SELLADO/glosario_parametros.md` (DEC-021). No abrir antes de ajustar un modelo.

---

## Limitations & Honest Caveats

- Macro variables are **calibrated approximations**, not actual ECB/GfK/DAX data. Do not use for real macro research.
- KYC volumes (13k–31k/week) are illustrative for a generic neobank DE. Not benchmarked against any specific company.
- Single-geo dataset. Meridian's geo-hierarchy identification mechanism cannot be tested without the multi-geo version.
- The DGP uses a clean adstock→Hill functional form. Real media response may include creative fatigue, competitive interaction, and cross-channel synergies not modelled here.
- `app_store_rank` is semi-endogenous (campaigns improve rank). Treat as a control with caution.

---

*Dataset by Paolo Baldriga · Interim CMO & AI/Analytics Executive · Author of Beyond the Algorithm newsletter*  
*Methodology: Bayesian MMM with seeded ground truth for parameter recovery validation*
