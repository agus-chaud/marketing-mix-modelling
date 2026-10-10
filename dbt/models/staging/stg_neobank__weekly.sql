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

),

-- IQR fences per media channel, used only to flag unusual spend weeks.
-- Flags never change values: outlier handling is a modelling decision.
fences as (

    select
        quantile_cont(google_brand_spend, 0.75)
            + 1.5 * (quantile_cont(google_brand_spend, 0.75) - quantile_cont(google_brand_spend, 0.25))     as brand_upper,
        quantile_cont(google_brand_spend, 0.25)
            - 1.5 * (quantile_cont(google_brand_spend, 0.75) - quantile_cont(google_brand_spend, 0.25))     as brand_lower,
        quantile_cont(apple_search_spend, 0.75)
            + 1.5 * (quantile_cont(apple_search_spend, 0.75) - quantile_cont(apple_search_spend, 0.25))     as apple_upper,
        quantile_cont(apple_search_spend, 0.25)
            - 1.5 * (quantile_cont(apple_search_spend, 0.75) - quantile_cont(apple_search_spend, 0.25))     as apple_lower,
        quantile_cont(tiktok_spend, 0.75)
            + 1.5 * (quantile_cont(tiktok_spend, 0.75) - quantile_cont(tiktok_spend, 0.25))                 as tiktok_upper,
        quantile_cont(ooh_spend, 0.75)
            + 1.5 * (quantile_cont(ooh_spend, 0.75) - quantile_cont(ooh_spend, 0.25))                       as ooh_upper
    from renamed

),

flagged as (

    select
        renamed.*,
        (
            google_brand_spend not between fences.brand_lower and fences.brand_upper
            or apple_search_spend not between fences.apple_lower and fences.apple_upper
            or tiktok_spend > fences.tiktok_upper
            or ooh_spend > fences.ooh_upper
        ) as is_suspect_media_outlier
    from renamed
    cross join fences

)

select * from flagged
