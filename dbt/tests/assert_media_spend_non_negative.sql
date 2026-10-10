-- Fails if any week has negative media spend or GRPs (impossible values).
select week_start
from {{ ref('stg_neobank__weekly') }}
where least(google_brand_spend, google_generic_spend, google_uac_spend, meta_spend,
            apple_search_spend, tiktok_spend, tv_grp, ooh_spend) < 0
