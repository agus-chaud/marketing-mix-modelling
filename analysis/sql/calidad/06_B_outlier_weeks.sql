-- Check 6: which weeks are flagged as media outliers, with their week index (0 = first week)
SELECT week_start,
       datediff('week', DATE '2021-01-04', week_start) AS week_index,
       google_brand_spend, apple_search_spend, tiktok_spend, ooh_spend
FROM main.stg_neobank__weekly
WHERE is_suspect_media_outlier
ORDER BY week_start;
