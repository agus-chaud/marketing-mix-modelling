-- Profile every column of the staging model: min, max, uniques, mean, std, median, % nulls
SELECT column_name,
       min,
       max,
       approx_unique,
       round(try_cast(avg AS DOUBLE), 1) AS avg,
       round(try_cast(std AS DOUBLE), 1) AS std,
       q50,
       null_percentage
FROM (SUMMARIZE main.stg_neobank__weekly);
