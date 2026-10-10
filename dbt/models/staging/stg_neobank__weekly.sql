-- Staging: one row per week, same values as the raw CSV.
-- Only renames and column selection; no business logic here.
with source as (

    select * from {{ source('raw', 'neobank_weekly') }}

),

renamed as (

    select
        -- grain
        weekstart                as week_start,

        -- KPIs
        kyc_completed,
        first_deposit,
        mau_delta,

        -- media (EUR, except tv_grp in gross rating points)
        google_brand_spend,
        google_generic_spend,
        google_uac_spend,
        meta_spend,
        apple_search_spend,
        tiktok_spend,
        tv_grp,
        ooh_spend,

        -- candidate controls
        referral_count,
        ecb_deposit_rate_pct,
        gfk_consumer_confidence,
        dax_weekly_return_pct,
        temp_de_avg_celsius,
        google_trends_neobank,
        unemployment_de_pct,
        app_store_rank,

        -- calendar and event flags (0/1)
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

    from source

)

select * from renamed
