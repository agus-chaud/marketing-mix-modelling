-- Check 6: IQR outliers on the KPI and media spend (count of weeks outside Q1-1.5*IQR, Q3+1.5*IQR)
WITH long AS (
    UNPIVOT main.stg_neobank__weekly
    ON kyc_completed, google_brand_spend, google_generic_spend, google_uac_spend,
       meta_spend, apple_search_spend, tiktok_spend, tv_grp, ooh_spend
    INTO NAME variable VALUE value
),
bounds AS (
    SELECT variable,
           quantile_cont(value, 0.25) AS q1,
           quantile_cont(value, 0.75) AS q3
    FROM long GROUP BY variable
)
SELECT b.variable,
       round(b.q1, 1)                                  AS q1,
       round(b.q3, 1)                                  AS q3,
       round(b.q3 + 1.5 * (b.q3 - b.q1), 1)            AS upper_fence,
       count(*) FILTER (WHERE l.value > b.q3 + 1.5 * (b.q3 - b.q1)
                           OR l.value < b.q1 - 1.5 * (b.q3 - b.q1)) AS n_outliers,
       count(*) FILTER (WHERE l.value = 0)              AS n_zero_weeks
FROM long l JOIN bounds b USING (variable)
GROUP BY ALL ORDER BY b.variable;
