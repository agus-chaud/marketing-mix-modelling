# Data quality report — stg_neobank__weekly

Phase T3 (ds-04-calidad-datos-dbt). Model: `stg_neobank__weekly`, 104 rows, 31 columns
(30 source columns + `is_suspect_media_outlier`). Grain: one row per week (Monday), 2021-01-04 to 2022-12-26.

**Result:** `dbt build` PASS=24 (1 model + 23 tests), WARN=1, ERROR=0 (identical across two runs). 24 data tests in total: 23 error-severity, 1 warn-severity.

## Findings

| # | Check | Profiling query | Finding |
|---|---|---|---|
| 1 | Column names | `analysis/sql/importacion/02_describe.sql` | All snake_case; only `weekstart` renamed (DEC-005). |
| 2 | Types | `analysis/sql/importacion/02_describe.sql` | DATE / BIGINT / DOUBLE as expected; no text columns with numbers. |
| 3 | Duplicates | `analysis/sql/calidad/03_A_duplicates.sql` | 0 duplicated weeks, 0 duplicated rows. |
| 4 | Missing values | `analysis/sql/calidad/00_summarize.sql` | 0% nulls in all 30 columns. No hidden markers possible (all numeric/date types). |
| 5 | Categorical (flags) | `analysis/sql/calidad/05_B_dummies.sql` | All 8 flags take only 0/1. |
| 6 | Numeric | `analysis/sql/calidad/06_B_outliers_kpi.sql`, `06_B_outlier_weeks.sql` | KPI has no IQR outliers. 7 weeks with unusual spend (Brand, Apple Search, TikTok, OOH), all matching planned budget shifts. Zero-spend weeks are channels switched off, not missing data. |
| 7 | ID columns | — | No ID columns besides `week_start` (the key). |
| 8 | Logic rules | `analysis/sql/calidad/08_C_logic_rules.sql` | 0 weeks with deposits > sign-ups, 0 negative spend, 0 non-positive KPI. |
| 9 | Calendar gaps | `analysis/sql/calidad/09_C_calendar_gaps.sql` | 103 consecutive 7-day steps, all Mondays: no gaps. |

## Tests and transformations by variable

| Variable | dbt test (severity) | SQL transformation | Flag | Status |
|---|---|---|---|---|
| `week_start` | `unique`, `not_null` (error); calendar continuity (error) | renamed from `weekstart` | — | applied |
| `kyc_completed` | `not_null` (error); `first_deposit <= kyc_completed` (error) | — | — | applied |
| `first_deposit` | `not_null` (error) | — | — | applied |
| 8 media columns | `not_null` (error); spend >= 0 (error) | — | — | applied |
| `google_brand_spend`, `apple_search_spend`, `tiktok_spend`, `ooh_spend` | outlier weeks (warn) | — | `is_suspect_media_outlier` | applied |
| 8 calendar/event flags | `accepted_values [0, 1]` (error) | — | — | applied |
| controls (macro, trends, rank, referral) | — | — | — | no issue found |

## Deferred to modelling

| Action | Why deferred |
|---|---|
| Imputation | Nothing to impute (0% nulls). |
| Winsorizing / trimming outlier weeks | Spend spikes are planned budget shifts and carry identification signal (DEC-007). |
| Scaling / normalisation | Done inside PyMC-Marketing; depends on the temporal validation split (DEC-008). |

## Decisions
DEC-006 (test severity), DEC-007 (flag outliers, do not correct), DEC-008 (no imputation or winsorizing in the warehouse).
