-- Q1: KPI level and growth by year
SELECT year(week_start)                      AS year,
       count(*)                              AS n_weeks,
       round(avg(kyc_completed))             AS mean_kyc,
       round(median(kyc_completed))          AS median_kyc,
       min(kyc_completed)                    AS min_kyc,
       max(kyc_completed)                    AS max_kyc,
       round(100.0 * avg(kyc_completed) / lag(avg(kyc_completed)) OVER (ORDER BY year(week_start)) - 100, 1) AS growth_pct
FROM main.stg_neobank__weekly
GROUP BY year(week_start)
ORDER BY year;
