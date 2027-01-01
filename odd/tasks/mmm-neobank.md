# Feature: mmm-neobank

## Objective
Portfolio project for a Semi-Senior Data Scientist role (MarTech): a Bayesian Marketing Mix Model
with PyMC-Marketing on the Kaggle `paolobaldriga/neobank-de-mmm` dataset, calibrated with a
simulated lift test, with data preparation in SQL (DuckDB + dbt-duckdb).

## Problem / Why
The role asks for MMM, experimentation, causal inference, time series, data validation and
Python/SQL pipelines. The dataset ships its data-generating process (`neobank_de_dgp.py`), so model
estimates can be checked against known ground truth (parameter recovery).

## Scope
- In: dbt project (sources, staging, quality tests, marts), EDA, baseline MMM, simulated
  go-dark lift test, calibrated MMM, ground-truth comparison, budget reallocation insight, README,
  GitHub Actions running `dbt build`.
- Out: Argentina covariate pipeline (dataset is German; deferred), cloud infra, API/app deploy.

## Constraints
- Deadline: 1 week (max 2) from 2026-10-09.
- Local and free. Python 3.12, conda env `mmm_argentina`.
- Ground truth stays sealed in `99_otros/ground_truth_SELLADO/` until the model is fitted.
- Teaching mode: every step explained to the user (trainee level, basic SQL).
- ds-* pipeline adapted: ds-07/ds-08 skipped (not applicable to Bayesian MMM); ds-09 replaced by
  PyMC-Marketing modelling.

## TDD
- Mode: off. Source: no project/session configuration and no explicit user choice.
- Functional checks: `dbt build` (models + tests), notebook execution.

## Delivery
- Strategy: ask-on-risk (default). Forecast: ~1,500 authored lines across tasks (will slice).

## Tasks
- [x] T1 Setup: folder tree (ds-01 convention), git repo, conda env with pymc-marketing, duckdb,
      dbt-duckdb. Route: inline (mechanical scaffold).
      Evidence: commit aa462ad. Env check: Python 3.12.15, pymc-marketing 1.2.0, pymc 6.3.2,
      duckdb 1.5.6, dbt-core 1.12.5, dbt-duckdb 1.11.0.
      Resolved in T6.0 (DEC-011): g++ not needed; run with the activated env.
      Note: template .gitignore excludes the raw CSV -> decide before T10 (CI needs data).
- [x] T2 dbt project: source over the raw CSV, `stg_neobank__weekly` model. Route: inline, taught step by step.
      Evidence: commit 2a5b69a; `dbt build` PASS=1; view has 104 rows, 2021-01-04..2022-12-26, week_start DATE. Decisions DEC-001..005.
- [x] T3 Data quality (ds-04-calidad-datos-dbt): dbt tests (unique week, not null, non-negative spend,
      continuous weekly grid). Route: inline.
      Evidence: dbt build PASS=24 WARN=1 ERROR=0 (twice). Report 06_resultados/calidad/informe_calidad_datos.md. DEC-006..008.
- [x] T4 EDA (ds-05-eda-dbt): trends, seasonality, spend flighting, correlations, `referral_count`
      endogeneity check. Route: inline.
      Evidence: 06_resultados/eda/EDA_report.md (Q1-Q5, hypotheses H1-H5), 7 figures, analysis/eda.py --block q1..q5. DEC-009.
- [x] T5 Mart `mart_mmm__weekly` ready for modelling. Route: inline.
      Evidence: dbt build PASS=32 WARN=1 ERROR=0 (TOTAL=33); 91 training + 13 holdout weeks (holdout 2022-10-03..2022-12-26). DEC-010.
- [x] T6 Baseline MMM (PyMC-Marketing): geometric adstock + saturation, controls, priors, fit,
      diagnostics (r-hat, ESS, posterior predictive). Route: inline.
      - [x] T6.0 Sampler check: no g++ needed (PyTensor 3.3.3 uses NumbaLinker); pm.sample needs the
            activated env PATH (MKL DLLs). Test model: 4 chains x 1000 draws in 11 s, r-hat 1.00. DEC-011.
      - [x] T6.1 Verified PyMC-Marketing 1.2.0 API (installed package + official MMM example); spec approved by user. DEC-012.
      - [x] T6.2 Notebook 03_notebooks/03_MMM_Base.ipynb (45 cells, executed, 0 errors, 6 figures in 06_resultados/modelado/figs).
            Evidence: prior predictive v1 median 1.56 vs observed 0.76 -> priors halved (v2 median 1.02).
            Train fit (91w): max r-hat 1.003, min ESS 1583, 0 divergences; MAPE 8.5%, R2 0.52, coverage 98%.
            Holdout (13w): MAPE 11.7%. Full fit (104w): r-hat 1.003, ESS > 1600, 1 isolated divergence (accepted, DEC-012); MAPE 8.7%.
            Brand/Apple saturation_beta posterior = prior (sd ratio 0.93/0.97); adstock_alpha ~ prior. Media ~36% of KPI.
            Models not saved (no NetCDF backend); T8 refits with seed 42.
- [x] T7 Simulated go-dark lift test for one channel; estimate lift with CausalPy. Route: inline.
      - [x] T7.0 Blind lab (delegated subagent, sealed-folder script) simulated Brand go-dark for 8 new weeks
            (2023-01-02..2023-02-20). Output 02_datos/01_Originales/experimento_brand_off_2023.csv (8 rows, 31 cols,
            brand = 0). 104-week regeneration matches original exactly. DEC-013.
      - [x] T7.1 User chose option 2: no CausalPy (0.9.0 would downgrade pymc 6.3.2 -> 5.28.5); hand-made ITS in PyMC. DEC-014.
      - [x] T7.2 Notebook 03_notebooks/04_Lift_Test_Brand.ipynb (26 cells, executed, 0 errors, 3 figures in 06_resultados/experimento/figs).
            Evidence: placebo (fit 0-95, predict 96-103) -1,061/week, 90% [-3,640, 1,531]. Experiment fit r-hat 1.004, ESS > 1,800, 0 div.
            Brand effect weeks 2-8: 4,542 KYC/week, 90% [2,171, 6,972], 17.2% of counterfactual; weeks 1-8: 3,842.
            MMM base said 1,392/week (3.3x lower). Lift table: x 23,204, delta_x -23,204, delta_y -4,542, sigma 1,463
            -> 06_resultados/experimento/lift_test_brand.csv (gitignored; rerun notebook 04 to regenerate).
- [x] T8 Calibrated MMM (`add_lift_test_measurements`); unseal ground truth; compare recovery
      baseline vs calibrated. Route: inline.
      - [x] T8.1 Verified pymc-marketing 1.2.0 source: build_model -> add_lift_test_measurements -> fit (fit reuses
            the built model); x/delta_x in EUR, delta_y/sigma in KYC (scaled internally by scalers); saturation-only
            comparison, valid because GeometricAdstock normalize=True. User chose lift test only (no experiment weeks
            as training rows). DEC-016.
      - [x] T8.2 Notebook 03_notebooks/05_MMM_Calibrado.ipynb (29 cells, executed with kernel mmm_argentina, 0 errors,
            4 figures in 06_resultados/calibracion/figs, 4 CSVs T8_*). Builder: scratchpad build_nb05.py.
            Evidence: 91w fits r-hat 1.003/1.004, ESS > 1,580, 0 div; 104w fits r-hat 1.003, ESS > 1,430, div 1 (base, same as T6)/0.
            Holdout MAPE 11.7% both (calibration does not hurt prediction). Base reproduces T6 exactly (Brand 1,392/week).
            Brand go-dark effect: base 1,438 [92, 3,885], calibrated 2,884 [735, 5,109], experiment 4,542 [2,171, 6,972].
            Brand beta sd ratio 0.92 (posterior shifted, not narrowed). Brand +147k KYC over 104w; other channels -19k;
            non-media share 63.5% -> 57.1%.
      - [x] T8.3 Pre-registration: 06_resultados/calibracion/T8_preregistro.md (+ force-added T8_contribution_by_channel.csv,
            T8_brand_comparison.csv) committed before unsealing; evaluation rules fixed in advance (relative error and
            90% coverage per channel on contributions/ROAS, winner by channel count, Brand vs lab true effect).
      - [x] T8.4 User OK -> unsealed. Notebook 05 Part 2 (sections 10-13, re-executed, 0 errors): pre-registered estimates
            read via `git show acc8d9c:...`, re-run diff 0. Truth via lab script exec (temp output; BRAND_ON kept).
            True Brand effect weeks 2-8: 1,258 KYC/week vs T7 4,542 (3.6x, outside 90%); error = counterfactual +2,098 + noise +1,185.
            Verdict (pre-registered rule): 4-4 channels, mean error base 44.9% vs calibrated 58.7% -> base wins. Brand error 16% vs 134%. DEC-017.
      - [x] T8.5 Final table (notebook 05 section 12, T8_truth_vs_models.csv) + chart T8_06; README findings/results/structure
            updated (truncated Brand/Apple bullet fixed); EDA_report hypotheses -> Estado tras T8 (H1 partial, H2 confirmed by
            truth not model, H3 confirmed, H4 rejected for temperature, H5 confirmed).
- [x] T9 Budget reallocation + insight report for non-technical stakeholders. Route: inline.
      - [x] T9.1 Verified pymc-marketing 1.2.0 optimizer: mmm.budget_optimizer(start, end, budgets_to_optimize) ->
            allocate_budget(total_budget, budget_bounds); total_budget is WEEKLY spend (repeated per period); bounds dict
            needs every channel (tv (0,0)). Probe: SLSQP success, sum preserved. Plan approved: last-13-week weekly budget,
            7 EUR channels, +/-30%, TV out, baseline MMM (DEC-018), pre-register then grade with truth. DEC-019.
      - [x] T9.2 Notebook 03_notebooks/06_Presupuesto.ipynb part 1 (executed, 0 errors): baseline refit reproduces Brand 144,722
            (r-hat 1.003, 1 div as T6). Budget 140,964 EUR/week. Recommendation: generic -30%, meta -1%, brand/uac/apple/tiktok/ooh +30%.
            Model-promised gain +646 KYC/week [41, 1,264], P(gain>0)=96%. Pre-registered in 06_resultados/presupuesto/T9_preregistro.md.
      - [x] T9.3 Notebook 06 part 2 (sections 6-9, 28 cells, re-executed, 0 errors): pre-registered plan read via git show 9cedff1
            (matches run). Real gain +227 KYC/week (inside model 90% [41, 1,264]; promised +646). Best possible with truth +314
            (captured 72%). Marginal per 1,000 EUR model/truth: tiktok 188/151, uac 98/66, ooh 49/49, apple 49/36, brand 26/28,
            meta 17/38, generic 11/23. DEC-020.
      - [x] T9.4 06_resultados/presupuesto/informe_presupuesto.md (plain language); README, decisions (DEC-019, DEC-020),
            lessons (2 cards), APRENDIZAJES, task file updated.
- [x] T10 README + GitHub Actions running `dbt build` on generated data (no Kaggle download). DEC-021.
- [x] Evaluation on 30 simulated datasets and power of the Brand experiment (notebooks 08 and 09). Rules pre-registered in
      commit 01b7147. Baseline 48.0% error, no version improves it; 8-week go-dark has 12% power. DEC-023.
- [ ] T11 Second MMM with `first_deposit` as target: which channels bring customers who deposit (compare channel ranking vs T6/T8).

## Acceptance criteria
- `dbt build` passes locally and in CI.
- MMM converges (r-hat < 1.01) and recovered parameters are compared with ground truth in a table.
- Decisions recorded with ds-documentar-decision.

## Progress
- 2026-10-09: dataset chosen and ground truth verified via DGP script. Folder tree + git created;
  env install running.
- 2026-10-12: T6 baseline MMM and T7 Brand go-dark lift test done.
- 2026-10-13: T9 done: reallocation real gain +227 KYC/week vs +646 promised (DEC-020); stakeholder report written.
- 2026-10-13: T8 done. Calibrated MMM, pre-registration, ground truth unsealed: T7 biased (1,258 real vs 4,542),
  baseline wins (DEC-017). T9 will use the baseline (DEC-018). Docs synced (README, EDA_report, decisions, lessons).

## Next step
T11.
