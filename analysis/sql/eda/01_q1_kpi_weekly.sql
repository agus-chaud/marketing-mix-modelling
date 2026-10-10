-- Q1: weekly KPI with an 8-week centred moving average and event flags
SELECT week_start,
       kyc_completed,
       avg(kyc_completed) OVER (ORDER BY week_start ROWS BETWEEN 4 PRECEDING AND 3 FOLLOWING) AS kyc_ma8,
       covid_digital_dummy, is_xmas, is_january, is_summer,
       ukraine_shock_dummy, competitor_campaign, regulatory_update_dummy
FROM main.stg_neobank__weekly
ORDER BY week_start;
