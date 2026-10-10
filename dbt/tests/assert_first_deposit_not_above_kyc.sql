-- Fails if a week has more first deposits than completed sign-ups
-- (an account must pass KYC before it can deposit).
select week_start, kyc_completed, first_deposit
from {{ ref('stg_neobank__weekly') }}
where first_deposit > kyc_completed
