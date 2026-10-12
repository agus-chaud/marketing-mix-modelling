-- Fails unless the holdout is exactly the last 13 weeks and the mart keeps all 104 weeks.
with summary as (
    select
        count(*)                                        as n_weeks,
        count(*) filter (where is_holdout)              as n_holdout,
        min(week_start) filter (where is_holdout)       as first_holdout_week,
        max(week_start) filter (where not is_holdout)   as last_training_week
    from {{ ref('mart_mmm__weekly') }}
)

select *
from summary
where n_weeks <> 104
   or n_holdout <> 13
   or last_training_week >= first_holdout_week
