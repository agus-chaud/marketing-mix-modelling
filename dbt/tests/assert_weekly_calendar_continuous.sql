-- Fails if the weekly series has gaps or misaligned weeks:
-- every week must be a Monday exactly 7 days after the previous one.
with ordered as (
    select
        week_start,
        week_start - lag(week_start) over (order by week_start) as days_since_previous
    from {{ ref('stg_neobank__weekly') }}
)

select week_start, days_since_previous
from ordered
where days_since_previous <> 7
   or dayname(week_start) <> 'Monday'
