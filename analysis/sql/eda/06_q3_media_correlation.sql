-- Q3: pairwise Pearson correlation between media channels and the time trend (week index)
WITH base AS (
    SELECT row_number() OVER (ORDER BY week_start) - 1 AS time_trend,
           google_brand_spend, google_generic_spend, google_uac_spend, meta_spend,
           apple_search_spend, tiktok_spend, tv_grp, ooh_spend
    FROM main.stg_neobank__weekly
),
long AS (
    SELECT * FROM (SELECT row_number() OVER () AS week_id, * FROM base)
    UNPIVOT (value FOR variable IN (time_trend, google_brand_spend, google_generic_spend, google_uac_spend,
                                    meta_spend, apple_search_spend, tiktok_spend, tv_grp, ooh_spend))
)
SELECT a.variable                    AS var_a,
       b.variable                    AS var_b,
       round(corr(a.value, b.value), 2) AS pearson_r
FROM long a
JOIN long b USING (week_id)
GROUP BY a.variable, b.variable
ORDER BY var_a, var_b;
