import os, io, pandas as pd, duckdb
from typing import Tuple, Dict, Any

def _infer_table_name(filename: str) -> str:
    name = os.path.basename(filename)
    name = name.lower()
    for ext in [".csv",".xlsx",".xls",".parquet",".json",".jsonl"]:
        if name.endswith(ext):
            name = name[: -len(ext)]
            break
    name = "".join(ch if ch.isalnum() or ch=="_" else "_" for ch in name)
    return name or "table1"

async def ingest_file(fileobj, filename: str, sheet: str | None = None) -> Tuple[str, Dict[str,str], Dict[str,Any]]:
    table = _infer_table_name(filename)
    data = await fileobj.read()
    bio = io.BytesIO(data)

    if filename.lower().endswith(".csv"):
        df = pd.read_csv(bio)
    elif filename.lower().endswith((".xlsx",".xls")):
        df = pd.read_excel(bio, sheet_name=sheet or 0)
    elif filename.lower().endswith(".parquet"):
        df = pd.read_parquet(bio)
    elif filename.lower().endswith(".jsonl"):
        df = pd.read_json(bio, lines=True)
    elif filename.lower().endswith(".json"):
        df = pd.read_json(bio)
    else:
        raise ValueError("Unsupported file type")

    con = duckdb.connect(os.getenv("DUCKDB_PATH","workspace.duckdb"))
    try:
        con.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM df")
        rows, cols = df.shape
        dtypes = {c: str(df[c].dtype) for c in df.columns}
        nulls = int(df.isna().sum().sum())
        dups = int(df.duplicated().sum())
    finally:
        con.close()

    return table, dtypes, {"rows": rows, "columns": cols, "duplicates": dups, "null_values": nulls}

def list_tables():
    con = duckdb.connect(os.getenv("DUCKDB_PATH","workspace.duckdb"))
    try:
        rows = con.execute("select table_name from information_schema.tables where table_schema='main'").fetchall()
    finally:
        con.close()
    return [r[0] for r in rows]

def get_table_schema(table: str):
    con = duckdb.connect(os.getenv("DUCKDB_PATH","workspace.duckdb"))
    try:
        rows = con.execute(f"describe {table}").fetchall()
    except Exception:
        con.close()
        return {}
    con.close()
    return {r[0]: r[1] for r in rows}
