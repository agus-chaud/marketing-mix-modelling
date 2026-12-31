"""Blind lab: Brand go-dark experiment (8 weeks after the dataset). Prints only allowed checks."""
import numpy as np, pandas as pd, os

ROOT = os.getcwd()  # run from the project root (notebooks 05 and 06 already do)
ORIG = os.path.join(ROOT, "02_datos", "01_Originales", "neobank_de_mmm_104w.csv")
OUT = os.path.join(ROOT, "02_datos", "01_Originales", "experimento_brand_off_2023.csv")
N0 = 104
NEW = 8
T = N0 + NEW
EXT_SEED = 20230102   # fresh noise for the 8 new weeks

gfk_monthly = {
    1:-8.8, 2:-12.9, 3:-6.2, 4:4.6, 5:6.4, 6:1.1,
    7:-0.9, 8:1.2, 9:0.9, 10:-0.5, 11:-1.9, 12:-6.8,
    13:-8.5, 14:-8.1, 15:-15.5, 16:-26.5, 17:-27.4, 18:-27.7,
    19:-30.9, 20:-36.5, 21:-36.8, 22:-41.9, 23:-40.2, 24:-37.8
}
temp_monthly = [1, 3, 7, 12, 16, 19, 21, 20, 16, 11, 5, 2]
CH = ["google_brand_spend","google_generic_spend","google_uac_spend","meta_spend",
      "apple_search_spend","tiktok_spend","tv_grp","ooh_spend"]

def flights(n, on_len, off_len, phase=0):
    m = np.zeros(n); i = phase
    while i < n:
        m[i:i+on_len] = 1; i += on_len + off_len
    return m

def ecb_fn(d):
    if d < pd.Timestamp("2022-07-27"): return -0.50
    elif d < pd.Timestamp("2022-09-14"): return 0.00
    elif d < pd.Timestamp("2022-11-02"): return 0.75
    elif d < pd.Timestamp("2022-12-21"): return 1.50
    else: return 2.00

def calendar(dates, t):
    month = dates.month.values
    period = 365.25 / 7
    c = {}
    c["sin52"] = np.sin(2*np.pi*t/period); c["cos52"] = np.cos(2*np.pi*t/period)
    c["isxmas"] = (((month == 12) & (dates.day >= 15)) | ((month == 1) & (dates.day <= 7))).astype(int)
    c["isjanuary"] = ((month == 1) & (dates.day > 7)).astype(int)
    c["issummer"] = np.isin(month, [7, 8]).astype(int)
    c["covid"] = ((dates >= "2021-01-04") & (dates <= "2021-03-29")).astype(int)
    c["ukraine"] = ((dates >= "2022-02-28") & (dates <= "2022-03-28")).astype(int)
    c["competitor"] = ((dates >= "2021-09-06") & (dates <= "2021-10-04")).astype(int)
    c["psd2"] = (dates >= "2021-09-14").astype(int)
    c["ecbhike"] = (dates >= "2022-07-25").astype(int)
    c["month"] = month
    return c

def assemble(dates, kyc, fd, mau, media, referral, ecb, cc, dax_ret, temp, trends, unemp, rank, cal):
    df = pd.DataFrame({"weekstart": dates.strftime("%Y-%m-%d"), "market": "DE"})
    df["kyc_completed"] = kyc; df["first_deposit"] = fd; df["mau_delta"] = mau
    for ch, x in media.items():
        df[ch] = x.round(1) if ch == "tv_grp" else x.round(0).astype(int)
    df["referral_count"] = referral.round(0).astype(int)
    df["ecb_deposit_rate_pct"] = ecb.round(2)
    df["gfk_consumer_confidence"] = cc.round(1)
    df["dax_weekly_return_pct"] = dax_ret.round(3)
    df["temp_de_avg_celsius"] = temp.round(1)
    df["google_trends_neobank"] = trends
    df["unemployment_de_pct"] = unemp
    df["app_store_rank"] = rank
    df["is_xmas"] = cal["isxmas"]; df["is_january"] = cal["isjanuary"]; df["is_summer"] = cal["issummer"]
    df["covid_digital_dummy"] = cal["covid"]; df["ukraine_shock_dummy"] = cal["ukraine"]
    df["competitor_campaign"] = cal["competitor"]; df["regulatory_update_dummy"] = cal["psd2"]
    df["ecb_hike_dummy"] = cal["ecbhike"]
    df["sin52"] = cal["sin52"].round(4); df["cos52"] = cal["cos52"].round(4)
    return df

# ====================== PART A: original 104-week regeneration ======================
def regen_original():
    rng = np.random.default_rng(2024)
    N = N0
    dates = pd.date_range("2021-01-04", periods=N, freq="W-MON")
    t = np.arange(N)
    cal = calendar(dates, t); month = cal["month"]; sin52 = cal["sin52"]; cos52 = cal["cos52"]
    ecb_rate = np.array([ecb_fn(d) for d in dates])
    consumer_confidence = np.array([gfk_monthly.get(int((i // 4) + 1), -15.0) + rng.normal(0, 1.5) for i in range(N)])
    dax_trend = np.concatenate([np.linspace(13800, 16000, 52), np.linspace(16000, 14000, 52)])
    dax_noise = rng.normal(0, 300, N)
    dax_level = dax_trend + dax_noise
    dax_level[59:65] -= np.linspace(0, 2200, 6)
    dax_level[65:] -= 2000
    dax_ret = np.diff(dax_level, prepend=dax_level[0]) / dax_level * 100
    temp_de = np.array([temp_monthly[(m - 1) % 12] + rng.normal(0, 1.5) for m in month])
    tb = 65 + 25 * np.exp(-0.5 * ((t % 52 - 2) / 8) ** 2)
    tc = 15 * np.exp(-0.5 * (t / 12) ** 2)
    ts = -12 * np.exp(-0.5 * ((t % 52 - 30) / 6) ** 2)
    trends = np.clip(tb + tc + ts + rng.normal(0, 3, N), 0, 100).round(1)
    unemp = np.clip(5.9 - 0.3 * t/N + 0.2 * sin52 + rng.normal(0, 0.1, N), 4.8, 6.5).round(1)
    app_rank = np.clip(3.0 - 0.6 * sin52 + rng.normal(0, 0.3, N), 1, 5).round(1)

    states = {}
    def ar1_pulse(name, base, vol, mask, lo=0.0):
        e = rng.normal(0, vol, N)
        s = np.zeros(N); s[0] = e[0]
        for i in range(1, N): s[i] = 0.4 * s[i-1] + e[i]
        states[name] = s[-1]
        return np.clip(base * (1 + s) * mask, lo, None)
    always = np.ones(N)
    f = lambda a, b, p=0: flights(N, a, b, p)
    gb = ar1_pulse("google_brand_spend", 20000, 0.06, always)
    gg = ar1_pulse("google_generic_spend", 44000, 0.18, always)
    gu = ar1_pulse("google_uac_spend", 14000, 0.22, f(6, 3, 2))
    me = ar1_pulse("meta_spend", 35000, 0.20, f(5, 4, 0))
    ap = ar1_pulse("apple_search_spend", 10000, 0.10, always)
    tk = ar1_pulse("tiktok_spend", 6000, 0.30, f(4, 6, 7))
    tv = ar1_pulse("tv_grp", 90, 0.25, f(4, 8, 4), lo=0) * f(4, 8, 4)
    oo = ar1_pulse("ooh_spend", 11000, 0.35, f(8, 4, 3))
    gg[35:45] *= 1.40; me[35:45] *= 0.65
    tk[75:85] *= 1.80; gu[75:85] *= 0.70
    oo[50:60] *= 1.60; ap[50:60] *= 0.85
    ramp = 1 + 0.20 * t / N
    for x in [gb, gg, gu, me, ap, tk]: x *= ramp
    media = dict(zip(CH, [gb, gg, gu, me, ap, tk, tv, oo]))

    GT = {
        "google_brand_spend":   (0.35, 0.7, 1.6, 1200),
        "google_generic_spend": (0.50, 1.0, 1.3, 2000),
        "google_uac_spend":     (0.60, 1.1, 1.4, 1100),
        "meta_spend":           (0.65, 1.2, 1.2, 1500),
        "apple_search_spend":   (0.45, 0.9, 1.5, 700),
        "tiktok_spend":         (0.72, 1.3, 1.1, 600),
        "tv_grp":               (0.88, 0.8, 1.0, 900),
        "ooh_spend":            (0.55, 1.0, 1.2, 500),
    }
    def adstock_fn(x, alpha, L=8):
        n = len(x)
        w = alpha ** np.arange(L + 1); w = w / w.sum()
        out = np.zeros(n)
        for l in range(L + 1): out[l:] += w[l] * x[:n-l]
        return out
    hill = lambda z, ec, sl: z ** sl / (z ** sl + ec ** sl)
    contrib = {}; norm = {}
    for ch, x in media.items():
        al, ec, sl, tg = GT[ch]
        a = adstock_fn(x, al)
        mean_a = a.mean() if a.mean() > 0 else 1
        sat = hill(a / mean_a, ec, sl)
        beta = tg / sat.mean()
        norm[ch] = (al, ec, sl, mean_a, beta)
        contrib[ch] = beta * sat

    referral = np.zeros(N)
    demand_base = np.linspace(7000, 11000, N)
    for i in range(N):
        lag = demand_base[i-1] if i > 0 else demand_base[0]
        referral[i] = max(0, 280 + 0.04 * lag + rng.normal(0, 22))

    stats = dict(cc=(consumer_confidence.mean(), consumer_confidence.std()),
                 tr=(trends.mean(), trends.std()), te=(temp_de.mean(), temp_de.std()),
                 ar=(app_rank.mean(), app_rank.std()))
    B = dict(ecb=600.0, cc=12.0, dax=-25.0, tr=22.0, te=-18.0, comp=-550.0, cov=2200.0,
             ukr=-800.0, psd=850.0, ar=-180.0, ref=2.0)
    def controls(ecb, cc, dax, tr, te, comp, cov, ukr, psd, ar, ref):
        return (B["ecb"]*ecb + B["cc"]*(cc-stats["cc"][0])/stats["cc"][1] + B["dax"]*dax
                + B["tr"]*(tr-stats["tr"][0])/stats["tr"][1] + B["te"]*(te-stats["te"][0])/stats["te"][1]
                + B["comp"]*comp + B["cov"]*cov + B["ukr"]*ukr + B["psd"]*psd
                + B["ar"]*(ar-stats["ar"][0])/stats["ar"][1] + B["ref"]*ref)
    ctrl = controls(ecb_rate, consumer_confidence, dax_ret, trends, temp_de, cal["competitor"],
                    cal["covid"], cal["ukraine"], cal["psd2"], app_rank, referral)
    baseline = 6500 + 40 * t
    seas = 1 + 0.15 * sin52 - 0.05 * cos52
    ev = 1400 * cal["isxmas"] + 650 * cal["isjanuary"] - 750 * cal["issummer"]
    base_series = baseline * seas + ev
    signal = base_series + sum(contrib.values()) + ctrl
    noise = rng.lognormal(mean=-0.5 * 0.12**2, sigma=0.12, size=N)
    kyc = np.clip(signal * noise, 1, None).round().astype(int)
    dep_rate = 0.60 + 0.05 * sin52 + rng.normal(0, 0.02, N)
    fd = np.clip((kyc * dep_rate * rng.lognormal(0, 0.05, N)), 1, None).round().astype(int)
    active = np.zeros(N); active[0] = 1_800_000
    for i in range(1, N): active[i] = active[i-1] * (1 - 0.007) + kyc[i-1] * 0.85
    mau = np.diff(active, prepend=active[0]).round().astype(int)

    df = assemble(dates, kyc, fd, mau, media, referral, ecb_rate, consumer_confidence, dax_ret,
                  temp_de, trends, unemp, app_rank, cal)
    return dict(df=df, media=media, states=states, norm=norm, dax_level=dax_level, active=active,
                kyc=kyc, controls=controls, referral=referral, N=N)

# ---- reproduction check
S = regen_original()
orig = pd.read_csv(ORIG)
reg = S["df"]
cols_ok = list(reg.columns) == list(orig.columns)
all_match = cols_ok and len(reg) == len(orig)
for c in orig.columns:
    if c in ("weekstart", "market"):
        all_match &= bool((reg[c].values == orig[c].values).all())
    else:
        all_match &= bool(np.allclose(reg[c].values.astype(float), orig[c].values.astype(float), atol=1e-9))
print("Regeneration matches original CSV:", "yes" if all_match else "no")
print("Columns compared:", len(orig.columns), "| column order identical:", cols_ok)
print("Max abs diff kyc_completed:", int(np.abs(reg["kyc_completed"].values - orig["kyc_completed"].values).max()))

# ====================== PART B: 8-week extension (Brand OFF) ======================
rng2 = np.random.default_rng(EXT_SEED)
dates_all = pd.date_range("2021-01-04", periods=T, freq="W-MON")
t_all = np.arange(T)
cal_all = calendar(dates_all, t_all)
ix = np.arange(N0, T)
dates_new = dates_all[N0:]
cal_new = {k: v[N0:] for k, v in cal_all.items()}
month_new = cal_new["month"]; sin_new = cal_new["sin52"]; t_new = t_all[N0:]

ecb_new = np.array([ecb_fn(d) for d in dates_new])
cc_new = np.array([gfk_monthly.get(int(i // 4) + 1, -15.0) + rng2.normal(0, 1.5) for i in ix])
# DAX: continue the second linear leg and the post-shock offset, fresh noise
dax_trend_new = 14000 + (-2000/51) * (ix - 103)
dax_lvl_new = dax_trend_new + rng2.normal(0, 300, NEW) - 2000
dax_full = np.concatenate([S["dax_level"], dax_lvl_new])
dax_ret_new = (np.diff(dax_full)[N0-1:]) / dax_lvl_new * 100
temp_new = np.array([temp_monthly[(m - 1) % 12] + rng2.normal(0, 1.5) for m in month_new])
tb = 65 + 25 * np.exp(-0.5 * ((t_new % 52 - 2) / 8) ** 2)
tc = 15 * np.exp(-0.5 * (t_new / 12) ** 2)
ts = -12 * np.exp(-0.5 * ((t_new % 52 - 30) / 6) ** 2)
trends_new = np.clip(tb + tc + ts + rng2.normal(0, 3, NEW), 0, 100).round(1)
unemp_new = np.clip(5.9 - 0.3 * t_new/N0 + 0.2 * sin_new + rng2.normal(0, 0.1, NEW), 4.8, 6.5).round(1)
rank_new = np.clip(3.0 - 0.6 * sin_new + rng2.normal(0, 0.3, NEW), 1, 5).round(1)

# media: continue AR(1) pulse states and flight schedules
spec = {
    "google_brand_spend":   (20000, 0.06, np.ones(T), True),
    "google_generic_spend": (44000, 0.18, np.ones(T), True),
    "google_uac_spend":     (14000, 0.22, flights(T, 6, 3, 2), True),
    "meta_spend":           (35000, 0.20, flights(T, 5, 4, 0), True),
    "apple_search_spend":   (10000, 0.10, np.ones(T), True),
    "tiktok_spend":         (6000,  0.30, flights(T, 4, 6, 7), True),
    "tv_grp":               (90,    0.25, flights(T, 4, 8, 4), False),
    "ooh_spend":            (11000, 0.35, flights(T, 8, 4, 3), False),
}
ramp_new = 1 + 0.20 * t_new / N0
media_new = {}
for ch in CH:
    base, vol, mask, ramped = spec[ch]
    e = rng2.normal(0, vol, NEW)
    s = np.zeros(NEW); prev = S["states"][ch]
    for k in range(NEW):
        s[k] = 0.4 * prev + e[k]; prev = s[k]
    m = mask[N0:]
    x = np.clip(base * (1 + s) * m, 0.0, None)
    if ch == "tv_grp": x = x * m
    if ramped: x = x * ramp_new
    media_new[ch] = x
media_new["google_brand_spend"] = np.zeros(NEW)   # EXPERIMENT: brand dark

# contributions with carryover from the full 112-week series
def adstock_full(x, alpha, L=8):
    n = len(x); w = alpha ** np.arange(L + 1); w = w / w.sum(); out = np.zeros(n)
    for l in range(L + 1): out[l:] += w[l] * x[:n-l]
    return out
tot = np.zeros(NEW)
for ch in CH:
    al, ec, sl, mean_a, beta = S["norm"][ch]
    xf = np.concatenate([S["media"][ch], media_new[ch]])
    z = adstock_full(xf, al)[N0:] / mean_a
    tot += beta * z ** sl / (z ** sl + ec ** sl)

# referral: continue demand base line, fresh noise
dem_ext = 7000 + (4000 / (N0 - 1)) * np.arange(T)
ref_new = np.array([max(0, 280 + 0.04 * dem_ext[i-1] + rng2.normal(0, 22)) for i in ix])

ctrl_new = S["controls"](ecb_new, cc_new, dax_ret_new, trends_new, temp_new, cal_new["competitor"],
                         cal_new["covid"], cal_new["ukraine"], cal_new["psd2"], rank_new, ref_new)
baseline = 6500 + 40 * t_new
seas = 1 + 0.15 * sin_new - 0.05 * cal_new["cos52"]
ev = 1400 * cal_new["isxmas"] + 650 * cal_new["isjanuary"] - 750 * cal_new["issummer"]
signal = baseline * seas + ev + tot + ctrl_new
noise = rng2.lognormal(mean=-0.5 * 0.12**2, sigma=0.12, size=NEW)
kyc_new = np.clip(signal * noise, 1, None).round().astype(int)
dep_rate = 0.60 + 0.05 * sin_new + rng2.normal(0, 0.02, NEW)
fd_new = np.clip(kyc_new * dep_rate * rng2.lognormal(0, 0.05, NEW), 1, None).round().astype(int)
kyc_full = np.concatenate([S["kyc"], kyc_new])
act = list(S["active"])
for i in range(N0, T): act.append(act[-1] * (1 - 0.007) + kyc_full[i-1] * 0.85)
mau_new = (np.diff(np.array(act))[N0-1:]).round().astype(int)

out = assemble(dates_new, kyc_new, fd_new, mau_new, media_new, ref_new, ecb_new, cc_new, dax_ret_new,
               temp_new, trends_new, unemp_new, rank_new, cal_new)
out.to_csv(OUT, index=False)

# ====================== sanity checks ======================
chk = pd.read_csv(OUT)
ds = pd.to_datetime(chk["weekstart"])
print("\nOutput:", OUT)
print("Rows:", len(chk), "| range:", ds.min().date(), "->", ds.max().date())
print("All Mondays:", bool((ds.dt.dayofweek == 0).all()), "| weekly steps ok:", bool((ds.diff().dropna() == pd.Timedelta(days=7)).all()))
print("Columns identical to original (names+order):", list(chk.columns) == list(orig.columns))
print("Brand spend all zero:", bool((chk["google_brand_spend"] == 0).all()))
sp = [c for c in chk.columns if c.endswith("_spend") or c == "tv_grp"]
print("Nulls:", int(chk.isna().sum().sum()), "| min of spend columns >= 0:", bool((chk[sp] >= 0).all().all()))
print("\nkyc_completed:", chk["kyc_completed"].tolist())
print(chk[["weekstart"] + sp].to_string(index=False))
