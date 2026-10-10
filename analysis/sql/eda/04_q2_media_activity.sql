-- Q2: activity profile per media channel (TV in GRPs, the rest in EUR)
WITH long AS (
    UNPIVOT (SELECT week_start, google_brand_spend, google_generic_spend, google_uac_spend, meta_spend,
                    apple_search_spend, tiktok_spend, tv_grp, ooh_spend
             FROM main.stg_neobank__weekly)
    ON google_brand_spend, google_generic_spend, google_uac_spend, meta_spend,
       apple_search_spend, tiktok_spend, tv_grp, ooh_spend
    INTO NAME channel VALUE spend
)
SELECT channel,
       count(*) FILTER (WHERE spend > 0)                                  AS active_weeks,
       round(100.0 * count(*) FILTER (WHERE spend > 0) / count(*), 1)     AS pct_active,
       round(sum(spend))                                                  AS total,
       round(100.0 * sum(spend) FILTER (WHERE channel <> 'tv_grp')
             / sum(sum(spend) FILTER (WHERE channel <> 'tv_grp')) OVER (), 1) AS pct_of_eur_budget,
       round(avg(spend) FILTER (WHERE spend > 0))                         AS mean_when_active,
       round(stddev(spend) / avg(spend), 2)                               AS coef_variation
FROM long
GROUP BY channel
ORDER BY pct_of_eur_budget DESC NULLS LAST;
