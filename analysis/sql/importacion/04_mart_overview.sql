-- T5: training vs holdout split of the modelling table
SELECT CASE WHEN is_holdout THEN 'holdout' ELSE 'training' END AS split,
       count(*)                       AS n_weeks,
       min(week_start)                AS first_week,
       max(week_start)                AS last_week,
       round(avg(kyc_completed))      AS mean_kyc,
       sum(is_xmas)                   AS xmas_weeks
FROM main.mart_mmm__weekly
GROUP BY ALL
ORDER BY first_week;
