-- Q4: correlation between the KPI and each candidate control, raw and after removing the linear trend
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
    ON ecb_deposit_rate_pct, gfk_consumer_confidence, dax_weekly_return_pct, temp_de_avg_celsius,
       google_trends_neobank, unemployment_de_pct, app_store_rank
    INTO NAME control VALUE value
)
SELECT control,
       round(corr(kyc_completed, value), 2) AS r_raw,
       round(corr(kyc_detrended, value), 2) AS r_detrended
FROM long
GROUP BY control
ORDER BY abs(r_detrended) DESC;
