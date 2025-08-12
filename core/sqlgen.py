import os, re
from typing import List, Optional
from openai import OpenAI

SYSTEM = (
    "You write SQL for a DuckDB/Snowflake-like dialect. "
    "Rules: Use SELECT or WITH only; no DDL/DML; include a LIMIT if absent; prefer existing table names."
)

def _extract_sql_prefixed(question: str) -> str | None:
    if not question: return None
    m = re.match(r"\s*sql\s*:\s*(.*)$", question, flags=re.I|re.S)
    return m.group(1).strip() if m else None

def generate_sql(question: str, data_refs: Optional[List[str]] = None) -> str:
    direct = _extract_sql_prefixed(question)
    if direct: return direct

    key = os.getenv("OPENAI_API_KEY")
    if not key:
        table = (data_refs or [None])[0]
        if table:
            return f"SELECT * FROM {table}"
        return "SELECT 1"

    client = OpenAI(api_key=key)
    schema_hint = ""
    try:
        from adapters.registry import get_registry
        reg = get_registry()
        dba = reg.get("duckdb")
        if dba:
            tables = dba.list_tables()
            if tables:
                schema_hint = "Available tables: " + ", ".join(tables[:20])
    except Exception:
        pass

    user = f"Question: {question}\n{schema_hint}"
    msgs = [
        {"role":"system","content": SYSTEM},
        {"role":"user","content": user},
    ]
    out = client.chat.completions.create(model="gpt-4o-mini", temperature=0, messages=msgs)
    sql = out.choices[0].message.content.strip()
    sql = re.sub(r"^```[a-zA-Z]*\s*","",sql)
    sql = re.sub(r"\s*```$","",sql)
    return sql
