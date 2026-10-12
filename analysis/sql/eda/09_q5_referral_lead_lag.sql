-- Q5: is referral_count a cause or a consequence of sign-ups?
-- Correlates referrals with sign-ups of the previous, same and next week, raw and detrended,
-- plus the correlation of referrals with the time trend.
WITH base AS (
    SELECT week_start, kyc_completed, referral_count,
           row_number() OVER (ORDER BY week_start) - 1 AS t
    FROM main.stg_neobank__weekly
),
fits AS (
    SELECT regr_slope(kyc_completed, t)  AS kyc_slope, regr_intercept(kyc_completed, t)  AS kyc_icpt,
           regr_slope(referral_count, t) AS ref_slope, regr_intercept(referral_count, t) AS ref_icpt
    FROM base
),
detrended AS (
    SELECT b.*,
           b.kyc_completed  - (f.kyc_icpt + f.kyc_slope * b.t) AS kyc_dt,
           b.referral_count - (f.ref_icpt + f.ref_slope * b.t) AS ref_dt
    FROM base b CROSS JOIN fits f
),
shifted AS (
    SELECT *,
           lag(kyc_completed)  OVER w AS kyc_prev_week,
           lead(kyc_completed) OVER w AS kyc_next_week,
           lag(kyc_dt)         OVER w AS kyc_dt_prev_week,
           lead(kyc_dt)        OVER w AS kyc_dt_next_week
    FROM detrended
    WINDOW w AS (ORDER BY week_start)
)
SELECT 'referrals vs sign-ups previous week' AS comparison, round(corr(referral_count, kyc_prev_week), 2) AS r_raw, round(corr(ref_dt, kyc_dt_prev_week), 2) AS r_detrended FROM shifted
UNION ALL
SELECT 'referrals vs sign-ups same week',     round(corr(referral_count, kyc_completed), 2), round(corr(ref_dt, kyc_dt), 2) FROM shifted
UNION ALL
SELECT 'referrals vs sign-ups next week',     round(corr(referral_count, kyc_next_week), 2), round(corr(ref_dt, kyc_dt_next_week), 2) FROM shifted
UNION ALL
SELECT 'referrals vs time trend',             round(corr(referral_count, t), 2), NULL FROM shifted
UNION ALL
SELECT 'sign-ups vs time trend',              round(corr(kyc_completed, t), 2), NULL FROM shifted;
