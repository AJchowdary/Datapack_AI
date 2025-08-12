import os, duckdb, pandas as pd

class DuckDBAdapter:
    def __init__(self, dbpath=None):
        self.dbpath = dbpath or os.getenv("DUCKDB_PATH","workspace.duckdb")

    def validate_sql(self, sql: str) -> None:
        return

    def query(self, sql: str) -> dict:
        con = duckdb.connect(self.dbpath)
        try:
            df = con.execute(sql).fetchdf()
        finally:
            con.close()
        return {"columns": list(df.columns), "rows": [list(x) for x in df.itertuples(index=False, name=None)]}

    def list_tables(self) -> list[str]:
        con = duckdb.connect(self.dbpath)
        try:
            rows = con.execute("select table_name from information_schema.tables where table_schema='main'").fetchall()
        finally:
            con.close()
        return [r[0].lower() for r in rows]
