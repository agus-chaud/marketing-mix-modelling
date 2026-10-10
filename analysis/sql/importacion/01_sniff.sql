-- Detect delimiter, header and inferred column types of the raw CSV
SELECT Delimiter, HasHeader, DateFormat, Columns
FROM sniff_csv('02_datos/01_Originales/neobank_de_mmm_104w.csv');
