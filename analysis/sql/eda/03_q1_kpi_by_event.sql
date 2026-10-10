-- Q1: naive comparison of mean KPI in event weeks vs the rest (descriptive only, confounded by trend)
WITH long AS (
    UNPIVOT (SELECT week_start, kyc_completed, covid_digital_dummy, is_xmas, is_january, is_summer,
                    ukraine_shock_dummy, competitor_campaign, regulatory_update_dummy
             FROM main.stg_neobank__weekly)
    ON covid_digital_dummy, is_xmas, is_january, is_summer,
       ukraine_shock_dummy, competitor_campaign, regulatory_update_dummy
    INTO NAME event VALUE active
)
SELECT event,
       count(*) FILTER (WHERE active = 1)                               AS n_event_weeks,
       round(avg(kyc_completed) FILTER (WHERE active = 1))               AS mean_kyc_event,
       round(avg(kyc_completed) FILTER (WHERE active = 0))               AS mean_kyc_rest,
       round(avg(kyc_completed) FILTER (WHERE active = 1)
           - avg(kyc_completed) FILTER (WHERE active = 0))               AS naive_diff
FROM long
GROUP BY event
ORDER BY naive_diff DESC;
