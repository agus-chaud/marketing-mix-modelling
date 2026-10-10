-- Check 3: duplicated weeks (primary key) and fully duplicated rows
SELECT count(*)                                       AS n_rows,
       count(DISTINCT week_start)                     AS n_distinct_weeks,
       count(*) - count(DISTINCT week_start)          AS n_duplicated_weeks,
       count(*) - (SELECT count(*) FROM (SELECT DISTINCT * FROM main.stg_neobank__weekly)) AS n_duplicated_rows
FROM main.stg_neobank__weekly;
