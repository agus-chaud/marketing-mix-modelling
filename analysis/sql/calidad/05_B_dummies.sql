-- Check 5: event/calendar flags must only take values 0 or 1
SELECT 'is_xmas' AS flag, is_xmas AS value, count(*) AS n FROM main.stg_neobank__weekly GROUP BY ALL
UNION ALL SELECT 'is_january', is_january, count(*) FROM main.stg_neobank__weekly GROUP BY ALL
UNION ALL SELECT 'is_summer', is_summer, count(*) FROM main.stg_neobank__weekly GROUP BY ALL
UNION ALL SELECT 'covid_digital_dummy', covid_digital_dummy, count(*) FROM main.stg_neobank__weekly GROUP BY ALL
UNION ALL SELECT 'ukraine_shock_dummy', ukraine_shock_dummy, count(*) FROM main.stg_neobank__weekly GROUP BY ALL
UNION ALL SELECT 'competitor_campaign', competitor_campaign, count(*) FROM main.stg_neobank__weekly GROUP BY ALL
UNION ALL SELECT 'regulatory_update_dummy', regulatory_update_dummy, count(*) FROM main.stg_neobank__weekly GROUP BY ALL
UNION ALL SELECT 'ecb_hike_dummy', ecb_hike_dummy, count(*) FROM main.stg_neobank__weekly GROUP BY ALL
ORDER BY flag, value;
