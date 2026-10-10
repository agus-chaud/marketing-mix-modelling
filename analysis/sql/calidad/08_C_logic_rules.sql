-- Check 8: business rules that must always hold (count of violating weeks)
SELECT count(*) FILTER (WHERE first_deposit > kyc_completed) AS deposits_above_signups,
       count(*) FILTER (WHERE least(google_brand_spend, google_generic_spend, google_uac_spend,
                                    meta_spend, apple_search_spend, tiktok_spend,
                                    tv_grp, ooh_spend) < 0)  AS negative_media_weeks,
       count(*) FILTER (WHERE kyc_completed <= 0)           AS non_positive_kpi_weeks
FROM main.stg_neobank__weekly;
