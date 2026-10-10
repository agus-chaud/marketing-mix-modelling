-- Variable typing for the EDA: role in the MMM, type, distinct values and % of zero weeks
WITH s AS (SELECT column_name, column_type, approx_unique FROM (SUMMARIZE main.stg_neobank__weekly))
SELECT column_name,
       column_type,
       approx_unique,
       CASE
           WHEN column_name = 'week_start'                                   THEN 'date (time index)'
           WHEN column_name = 'kyc_completed'                                THEN 'target (KPI)'
           WHEN column_name IN ('first_deposit', 'mau_delta')                THEN 'secondary KPI (not used as input)'
           WHEN column_name LIKE '%_spend' OR column_name = 'tv_grp'         THEN 'media (continuous)'
           WHEN column_name LIKE 'is_%' OR column_name LIKE '%_dummy'
                OR column_name = 'competitor_campaign'                       THEN 'binary flag'
           WHEN column_name IN ('sin52', 'cos52')                            THEN 'seasonality term'
           WHEN column_name = 'referral_count'                               THEN 'candidate control (suspect endogenous)'
           ELSE 'candidate control (continuous)'
       END AS role,
       CASE
           WHEN column_type = 'DATE'                     THEN 'type DATE'
           WHEN approx_unique <= 2                       THEN 'approx_unique <= 2'
           WHEN column_name LIKE '%_spend' OR column_name = 'tv_grp' THEN 'name pattern *_spend / tv_grp'
           ELSE 'numeric with approx_unique > 2'
       END AS rule_applied
FROM s
ORDER BY role, column_name;
