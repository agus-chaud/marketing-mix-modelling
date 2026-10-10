-- Warning only: lists weeks with unusual media spend so they are reviewed before modelling.
{{ config(severity='warn') }}

select week_start, google_brand_spend, apple_search_spend, tiktok_spend, ooh_spend
from {{ ref('stg_neobank__weekly') }}
where is_suspect_media_outlier
