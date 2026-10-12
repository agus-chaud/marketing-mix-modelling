-- Q4: correlation between the KPI and each channel's spend 0-4 weeks earlier.
-- The KPI is detrended first (residual of a linear trend) so the shared growth does not inflate correlations.
WITH base AS (
    SELECT *, row_number() OVER (ORDER BY week_start) - 1 AS t
    FROM main.stg_neobank__weekly
),
trend AS (
    SELECT regr_slope(kyc_completed, t) AS slope, regr_intercept(kyc_completed, t) AS intercept FROM base
),
detrended AS (
    SELECT b.*, b.kyc_completed - (tr.intercept + tr.slope * b.t) AS kyc_detrended
    FROM base b CROSS JOIN trend tr
),
long AS (
    UNPIVOT detrended
    ON google_brand_spend, google_generic_spend, google_uac_spend, meta_spend,
       apple_search_spend, tiktok_spend, tv_grp, ooh_spend
    INTO NAME channel VALUE spend
),
lagged AS (
    SELECT channel, kyc_completed, kyc_detrended, lag_weeks,
           lag(spend, lag_weeks) OVER (PARTITION BY channel, lag_weeks ORDER BY week_start) AS spend_lagged
    FROM long CROSS JOIN range(0, 5) AS r(lag_weeks)
)
SELECT channel,
       lag_weeks,
       round(corr(kyc_completed, spend_lagged), 2) AS r_raw,
       round(corr(kyc_detrended, spend_lagged), 2) AS r_detrended
FROM lagged
GROUP BY channel, lag_weeks
ORDER BY channel, lag_weeks;
