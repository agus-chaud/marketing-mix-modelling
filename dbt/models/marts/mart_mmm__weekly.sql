-- Modelling table for the MMM: one row per week with the target, media, controls,
-- an explicit time trend and the holdout flag for out-of-sample validation.
-- Excluded on purpose (DEC-009): first_deposit, mau_delta (post-treatment), referral_count (trend proxy).

{% set holdout_weeks = 13 %}

with staging as (

    select * from {{ ref('stg_neobank__weekly') }}

),

indexed as (

    select
        *,
        row_number() over (order by week_start) - 1    as time_index,
        row_number() over (order by week_start desc)   as weeks_from_end
    from staging

)

select
    -- grain and time
    week_start,
    time_index,
    weeks_from_end <= {{ holdout_weeks }}             as is_holdout,

    -- target
    kyc_completed,

    -- media
    google_brand_spend,
    google_generic_spend,
    google_uac_spend,
    meta_spend,
    apple_search_spend,
    tiktok_spend,
    tv_grp,
    ooh_spend,

    -- continuous controls (final selection happens in the model, by causal logic)
    ecb_deposit_rate_pct,
    gfk_consumer_confidence,
    dax_weekly_return_pct,
    temp_de_avg_celsius,
    google_trends_neobank,
    unemployment_de_pct,
    app_store_rank,

    -- calendar and event flags
    is_xmas,
    is_january,
    is_summer,
    covid_digital_dummy,
    ukraine_shock_dummy,
    competitor_campaign,
    regulatory_update_dummy,
    ecb_hike_dummy,

    -- yearly seasonality terms
    sin52,
    cos52

from indexed
order by week_start
