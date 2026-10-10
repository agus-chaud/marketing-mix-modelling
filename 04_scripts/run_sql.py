"""Run a .sql file against the project DuckDB warehouse and print the result.

Usage (from the project root):
    python 04_scripts/run_sql.py analysis/sql/calidad/00_summarize.sql
"""
import sys

import duckdb

DB_PATH = "02_datos/04_Caches/mmm.duckdb"


def main(sql_path: str) -> None:
    con = duckdb.connect(DB_PATH, read_only=True)
    try:
        with open(sql_path, encoding="utf-8") as f:
            con.sql(f.read()).show(max_rows=80, max_width=250)
    finally:
        con.close()


if __name__ == "__main__":
    main(sys.argv[1])
