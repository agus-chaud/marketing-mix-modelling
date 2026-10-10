-- Column names and types inferred by DuckDB using the full file
DESCRIBE SELECT * FROM read_csv_auto('02_datos/01_Originales/neobank_de_mmm_104w.csv', sample_size = -1);
