-- Q2: weekly media series in long format for plotting
UNPIVOT (SELECT week_start, google_brand_spend, google_generic_spend, google_uac_spend, meta_spend,
                apple_search_spend, tiktok_spend, tv_grp, ooh_spend
         FROM main.stg_neobank__weekly)
ON google_brand_spend, google_generic_spend, google_uac_spend, meta_spend,
   apple_search_spend, tiktok_spend, tv_grp, ooh_spend
INTO NAME channel VALUE spend
ORDER BY channel, week_start;
