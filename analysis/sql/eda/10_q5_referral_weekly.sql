-- Q5: weekly referrals and sign-ups, each indexed to its own mean (mean = 100), for a shared-scale plot
SELECT week_start,
       100.0 * referral_count / avg(referral_count) OVER () AS referrals_index,
       100.0 * kyc_completed  / avg(kyc_completed)  OVER () AS signups_index
FROM main.stg_neobank__weekly
ORDER BY week_start;
