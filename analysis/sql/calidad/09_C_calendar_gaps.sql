-- Check 9: the weekly calendar has no gaps (each week exactly 7 days after the previous one)
WITH ordered AS (
    SELECT week_start,
           week_start - lag(week_start) OVER (ORDER BY week_start) AS days_since_previous,
           dayname(week_start)                                    AS weekday
    FROM main.stg_neobank__weekly
)
SELECT days_since_previous, weekday, count(*) AS n_weeks
FROM ordered GROUP BY ALL ORDER BY n_weeks DESC;
