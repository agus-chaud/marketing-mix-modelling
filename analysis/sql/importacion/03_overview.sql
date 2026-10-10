-- Row count, date range and distinct weeks
SELECT count(*)                  AS n_rows,
       min(weekstart)            AS first_week,
       max(weekstart)            AS last_week,
       count(DISTINCT weekstart) AS n_weeks,
       count(DISTINCT market)    AS n_markets
FROM read_csv_auto('02_datos/01_Originales/neobank_de_mmm_104w.csv');
