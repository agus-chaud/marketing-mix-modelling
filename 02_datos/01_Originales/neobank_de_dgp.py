"""
Neobank DE — Synthetic MMM Dataset for Parameter Recovery v2
Period: 2021-01-04 → 2022-12-26 (104 weeks)
"""
import numpy as np
import pandas as pd
import json

rng = np.random.default_rng(2024)
N = 104
dates = pd.date_range("2021-01-04", periods=N, freq="W-MON")
t = np.arange(N)
month = dates.month.values

# ── 1. CALENDAR FEATURES ────────────────────────────────────────────────────
period = 365.25 / 7
sin52 = np.sin(2 * np.pi * t / period)
cos52 = np.cos(2 * np.pi * t / period)

isxmas        = (((month == 12) & (dates.day >= 15)) | ((month == 1) & (dates.day <= 7))).astype(int)
isjanuary     = ((month == 1) & (dates.day > 7)).astype(int)
issummer      = np.isin(month, [7, 8]).astype(int)

# Events 2021-2022 — not associated with any specific company
# COVID digital banking tailwind — Q1 2021 (lockdown-driven digital adoption)
covid_digital  = ((dates >= "2021-01-04") & (dates <= "2021-03-29")).astype(int)
# Ukraine war uncertainty — Feb-Mar 2022 (economic shock, mixed fintech effect)
ukraine_shock  = ((dates >= "2022-02-28") & (dates <= "2022-03-28")).astype(int)
# Competitor major campaign — Sep 2021
competitor_campaign = ((dates >= "2021-09-06") & (dates <= "2021-10-04")).astype(int)
# PSD2 SCA enforcement deadline — Sep 2021 structural break (real EU-wide event)
# Strong Customer Authentication became mandatory → boosted neobank adoption
psd2_break     = (dates >= "2021-09-14").astype(int)
# ECB rate hike start — Jul 2022
ecb_hike_start = (dates >= "2022-07-25").astype(int)

# ── 2. MACRO CONTROLS (calibrated to real 2021-2022 DE trajectories) ────────
# ECB deposit facility rate
ecb_rate = np.zeros(N)
for i, d in enumerate(dates):
    if d < pd.Timestamp("2022-07-27"):   ecb_rate[i] = -0.50
    elif d < pd.Timestamp("2022-09-14"): ecb_rate[i] =  0.00
    elif d < pd.Timestamp("2022-11-02"): ecb_rate[i] =  0.75
    elif d < pd.Timestamp("2022-12-21"): ecb_rate[i] =  1.50
    else:                                 ecb_rate[i] =  2.00

# GfK Consumer Confidence DE 2021-2022 (approximate real trajectory)
gfk_monthly = {
    1:-8.8, 2:-12.9, 3:-6.2, 4:4.6, 5:6.4, 6:1.1,
    7:-0.9, 8:1.2, 9:0.9, 10:-0.5, 11:-1.9, 12:-6.8,   # 2021
    13:-8.5, 14:-8.1, 15:-15.5, 16:-26.5, 17:-27.4, 18:-27.7,
    19:-30.9, 20:-36.5, 21:-36.8, 22:-41.9, 23:-40.2, 24:-37.8 # 2022
}
consumer_confidence = np.array([
    gfk_monthly.get(int((i // 4) + 1), -15.0) + rng.normal(0, 1.5) for i in range(N)
])

# DAX 2021-2022: rise to ~16000 then Ukraine crash to ~12000, partial recovery
dax_trend = np.concatenate([
    np.linspace(13800, 16000, 52),
    np.linspace(16000, 14000, 52)
])
dax_noise = rng.normal(0, 300, N)
dax_level = dax_trend + dax_noise
# Ukraine shock — sharp drop weeks 60-64
dax_level[59:65] -= np.linspace(0, 2200, 6)
dax_level[65:] -= 2000
dax_weekly_return = np.diff(dax_level, prepend=dax_level[0]) / dax_level * 100

# Temperature DE
temp_monthly = [1, 3, 7, 12, 16, 19, 21, 20, 16, 11, 5, 2]
temp_de = np.array([
    temp_monthly[(m - 1) % 12] + rng.normal(0, 1.5) for m in month
])

# Google Trends "neobank konto" — higher in 2021 (COVID digital boom), normalizing 2022
trends_base = 65 + 25 * np.exp(-0.5 * ((t % 52 - 2) / 8) ** 2)
trends_covid = 15 * np.exp(-0.5 * (t / 12) ** 2)  # COVID boost fading
trends_summer = -12 * np.exp(-0.5 * ((t % 52 - 30) / 6) ** 2)
google_trends_neobank = np.clip(trends_base + trends_covid + trends_summer + rng.normal(0, 3, N), 0, 100).round(1)

# Unemployment rate DE 2021-2022 (elevated post-COVID, recovering)
unemployment_de = np.clip(5.9 - 0.3 * t/N + 0.2 * sin52 + rng.normal(0, 0.1, N), 4.8, 6.5).round(1)

# App store rank
app_store_rank = np.clip(3.0 - 0.6 * sin52 + rng.normal(0, 0.3, N), 1, 5).round(1)

# ── 3. MEDIA CHANNELS ────────────────────────────────────────────────────────
def ar1_pulse(base, vol, mask, rng_, lo=0.0):
    e = rng_.normal(0, vol, N)
    s = np.zeros(N); s[0] = e[0]
    for i in range(1, N): s[i] = 0.4 * s[i-1] + e[i]
    return np.clip(base * (1 + s) * mask, lo, None)

def flights(on_len, off_len, phase=0):
    m = np.zeros(N)
    i = phase
    while i < N:
        m[i:i+on_len] = 1; i += on_len + off_len
    return m

always = np.ones(N)

google_brand   = ar1_pulse(20000, 0.06, always, rng)
google_generic = ar1_pulse(44000, 0.18, always, rng)
google_uac     = ar1_pulse(14000, 0.22, flights(6, 3, phase=2), rng)
meta           = ar1_pulse(35000, 0.20, flights(5, 4, phase=0), rng)
apple_search   = ar1_pulse(10000, 0.10, always, rng)
tiktok         = ar1_pulse(6000,  0.30, flights(4, 6, phase=7), rng)
tv_grp         = ar1_pulse(90,    0.25, flights(4, 8, phase=4), rng, lo=0) * flights(4, 8, phase=4)
ooh_spend      = ar1_pulse(11000, 0.35, flights(8, 4, phase=3), rng)

# Budget reallocations
google_generic[35:45] *= 1.40; meta[35:45] *= 0.65
tiktok[75:85] *= 1.80; google_uac[75:85] *= 0.70
ooh_spend[50:60] *= 1.60; apple_search[50:60] *= 0.85

# Growth ramp
growth_ramp = 1 + 0.20 * t / N
for ch in [google_brand, google_generic, google_uac, meta, apple_search, tiktok]:
    ch *= growth_ramp

media = {
    "google_brand_spend":   google_brand,
    "google_generic_spend": google_generic,
    "google_uac_spend":     google_uac,
    "meta_spend":           meta,
    "apple_search_spend":   apple_search,
    "tiktok_spend":         tiktok,
    "tv_grp":               tv_grp,
    "ooh_spend":            ooh_spend,
}

# ── 4. GROUND-TRUTH PARAMETERS (unchanged) ──────────────────────────────────
GT = {
    "google_brand_spend":   dict(alpha=0.35, ec=0.7,  slope=1.6, target=1200),
    "google_generic_spend": dict(alpha=0.50, ec=1.0,  slope=1.3, target=2000),
    "google_uac_spend":     dict(alpha=0.60, ec=1.1,  slope=1.4, target=1100),
    "meta_spend":           dict(alpha=0.65, ec=1.2,  slope=1.2, target=1500),
    "apple_search_spend":   dict(alpha=0.45, ec=0.9,  slope=1.5, target=700),
    "tiktok_spend":         dict(alpha=0.72, ec=1.3,  slope=1.1, target=600),
    "tv_grp":               dict(alpha=0.88, ec=0.8,  slope=1.0, target=900),
    "ooh_spend":            dict(alpha=0.55, ec=1.0,  slope=1.2, target=500),
}

def adstock_fn(x, alpha, L=8):
    w = alpha ** np.arange(L + 1); w = w / w.sum()
    out = np.zeros(N)
    for l in range(L + 1): out[l:] += w[l] * x[:N-l]
    return out

def hill_fn(z, ec, slope):
    return z ** slope / (z ** slope + ec ** slope)

contrib = {}
for ch, x in media.items():
    p = GT[ch]
    a = adstock_fn(x, p["alpha"])
    mean_a = a.mean() if a.mean() > 0 else 1
    z = a / mean_a
    sat = hill_fn(z, p["ec"], p["slope"])
    beta = p["target"] / sat.mean()
    GT[ch]["beta_true"] = float(beta)
    contrib[ch] = beta * sat

# ── 5. CONTROLS ──────────────────────────────────────────────────────────────
beta_ecb_rate          =  600.0
beta_consumer_conf     =   12.0
beta_dax_return        =  -25.0
beta_google_trends     =   22.0
beta_temp              =  -18.0
beta_competitor        = -550.0
beta_covid_digital     = 2200.0
beta_ukraine           = -800.0
beta_psd2_break        =  850.0
beta_app_rank          = -180.0
beta_referral_true     =   2.0

referral = np.zeros(N)
demand_base = np.linspace(7000, 11000, N)
for i in range(N):
    lag = demand_base[i-1] if i > 0 else demand_base[0]
    referral[i] = max(0, 280 + 0.04 * lag + rng.normal(0, 22))

control_contribution = (
    beta_ecb_rate * ecb_rate +
    beta_consumer_conf * (consumer_confidence - consumer_confidence.mean()) / consumer_confidence.std() +
    beta_dax_return * dax_weekly_return +
    beta_google_trends * (google_trends_neobank - google_trends_neobank.mean()) / google_trends_neobank.std() +
    beta_temp * (temp_de - temp_de.mean()) / temp_de.std() +
    beta_competitor * competitor_campaign +
    beta_covid_digital * covid_digital +
    beta_ukraine * ukraine_shock +
    beta_psd2_break * psd2_break +
    beta_app_rank * (app_store_rank - app_store_rank.mean()) / app_store_rank.std() +
    beta_referral_true * referral
)

# ── 6. BASELINE ───────────────────────────────────────────────────────────────
baseline = 6500 + 40 * t
seas = 1 + 0.15 * sin52 - 0.05 * cos52
event_effect = 1400 * isxmas + 650 * isjanuary - 750 * issummer
base_series = baseline * seas + event_effect

# ── 7. KPI ────────────────────────────────────────────────────────────────────
signal = base_series + sum(contrib.values()) + control_contribution
noise = rng.lognormal(mean=-0.5 * 0.12**2, sigma=0.12, size=N)
kyc_completed = np.clip(signal * noise, 1, None).round().astype(int)

deposit_rate = 0.60 + 0.05 * sin52 + rng.normal(0, 0.02, N)
first_deposit = np.clip((kyc_completed * deposit_rate * rng.lognormal(0, 0.05, N)), 1, None).round().astype(int)

churn_rate = 0.007
active_base = np.zeros(N); active_base[0] = 1_800_000
for i in range(1, N):
    active_base[i] = active_base[i-1] * (1 - churn_rate) + kyc_completed[i-1] * 0.85
mau_delta = np.diff(active_base, prepend=active_base[0]).round().astype(int)

# ── 8. DATAFRAME ─────────────────────────────────────────────────────────────
df = pd.DataFrame({"weekstart": dates.strftime("%Y-%m-%d"), "market": "DE"})
df["kyc_completed"]   = kyc_completed
df["first_deposit"]   = first_deposit
df["mau_delta"]       = mau_delta

for ch, x in media.items():
    df[ch] = x.round(1) if ch == "tv_grp" else x.round(0).astype(int)

df["referral_count"]          = referral.round(0).astype(int)
df["ecb_deposit_rate_pct"]    = ecb_rate.round(2)
df["gfk_consumer_confidence"] = consumer_confidence.round(1)
df["dax_weekly_return_pct"]   = dax_weekly_return.round(3)
df["temp_de_avg_celsius"]     = temp_de.round(1)
df["google_trends_neobank"]   = google_trends_neobank
df["unemployment_de_pct"]     = unemployment_de
df["app_store_rank"]          = app_store_rank
df["is_xmas"]                 = isxmas
df["is_january"]              = isjanuary
df["is_summer"]               = issummer
df["covid_digital_dummy"]     = covid_digital
df["ukraine_shock_dummy"]     = ukraine_shock
df["competitor_campaign"]     = competitor_campaign
df["regulatory_update_dummy"] = psd2_break
df["ecb_hike_dummy"]          = ecb_hike_start
df["sin52"]                   = sin52.round(4)
df["cos52"]                   = cos52.round(4)

# ── 9. DIAGNOSTICS ────────────────────────────────────────────────────────────
from numpy.linalg import inv
spend_cols = ["google_brand_spend","google_generic_spend","google_uac_spend",
              "meta_spend","apple_search_spend","tiktok_spend","ooh_spend"]
X = df[spend_cols].values.astype(float)
Xs = (X - X.mean(0)) / X.std(0)
R = np.corrcoef(Xs.T)
vif = np.diag(inv(R))
contrib_share = {ch: float(contrib[ch].sum() / kyc_completed.sum()) for ch in media}
roas = {ch: float(contrib[ch].sum() / (media[ch].sum() if media[ch].sum() > 0 else np.nan)) for ch in media}
baseline_share = float(base_series.sum() / kyc_completed.sum())

print(f"N={N} | Period: {dates[0].date()} → {dates[-1].date()}")
print(f"KYC [{kyc_completed.min()}, {kyc_completed.max()}] | CV={kyc_completed.std()/kyc_completed.mean():.3f}")
print(f"Baseline share: {baseline_share:.3f} | Media: {sum(contrib_share.values()):.3f}")
print(f"Max VIF: {vif.max():.2f} | Max |r|: {np.abs(R-np.eye(7)).max():.3f}")
print(f"ECB range: {ecb_rate.min():.2f}–{ecb_rate.max():.2f}%")
print(f"GfK range: {consumer_confidence.min():.1f}–{consumer_confidence.max():.1f}")
print(f"\nEvent weeks: covid={covid_digital.sum()} ukraine={ukraine_shock.sum()} psd2={psd2_break.sum()} competitor={competitor_campaign.sum()}")
for ch in media:
    print(f"  {ch:<25} share={contrib_share[ch]:.3f}  roas={roas[ch]:.4f}")

# ── 10. SAVE ──────────────────────────────────────────────────────────────────
df.to_csv("/home/claude/neobank_de_mmm_104w.csv", index=False)

gt_out = {
    "meta": {
        "description": "Neobank DE synthetic MMM — Parameter Recovery Dataset v2",
        "disclaimer": "This dataset was not inspired by or derived from any specific company's data. All values are synthetic and illustrative.",
        "weeks": N,
        "period": "2021-01-04 to 2022-12-26",
        "market": "Germany (DE)",
        "kpi_primary": "kyc_completed",
        "noise": "lognormal sigma=0.12",
        "baseline_share": round(baseline_share, 4),
        "media_total_share": round(sum(contrib_share.values()), 4),
        "warning": "Do not open this file before fitting your model."
    },
    "channels": {
        ch: {
            "alpha_adstock_decay":    GT[ch]["alpha"],
            "ec_hill_halfsaturation": GT[ch]["ec"],
            "slope_hill":             GT[ch]["slope"],
            "beta_max_contribution":  round(GT[ch]["beta_true"], 2),
            "true_contribution_share": round(contrib_share[ch], 4),
            "true_roas_kyc_per_eur":  round(roas[ch], 4) if ch != "tv_grp" else None,
            "true_roas_unit":         "KYC/EUR" if ch != "tv_grp" else "KYC/GRP"
        } for ch in media
    },
    "controls": {
        "ecb_deposit_rate_pct":    {"true_beta": beta_ecb_rate,      "note": "KYC per 1pp rate"},
        "gfk_consumer_confidence": {"true_beta": beta_consumer_conf, "note": "per 1 SD"},
        "dax_weekly_return_pct":   {"true_beta": beta_dax_return,    "note": "per 1 SD"},
        "google_trends_neobank":   {"true_beta": beta_google_trends, "note": "per 1 SD"},
        "temp_de_avg_celsius":     {"true_beta": beta_temp,          "note": "per 1 SD"},
        "covid_digital_dummy":     {"true_beta": beta_covid_digital, "note": "COVID lockdown digital adoption wave, Q1 2021"},
        "ukraine_shock_dummy":     {"true_beta": beta_ukraine,       "note": "Economic uncertainty shock, Feb-Mar 2022"},
        "competitor_campaign":     {"true_beta": beta_competitor,    "note": "per active week"},
        "regulatory_update_dummy": {"true_beta": beta_psd2_break,    "note": "PSD2 SCA enforcement — permanent structural break Sep 2021. EU-wide, not company-specific."},
        "ecb_hike_dummy":          {"true_beta": 0,                  "note": "ECB rate hike start Jul 2022 — use as interaction with ecb_deposit_rate_pct"},
        "app_store_rank":          {"true_beta": beta_app_rank,      "note": "per 1 SD"},
        "referral_count": {
            "true_beta": beta_referral_true,
            "note": "ENDOGENEITY TRAP: driven by lagged demand. True causal beta near-zero (2.0). Naive model will over-credit referral."
        }
    }
}

json.dump(gt_out, open("/home/claude/neobank_de_ground_truth.json", "w"), indent=2)
print("\nSaved CSV and JSON")
print(f"CSV shape: {df.shape} | columns: {list(df.columns)}")
