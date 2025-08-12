from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv
import os, uuid

from workspace_io.ingest import ingest_file, list_tables, get_table_schema
from core.router import route_intent
from core.sqlgen import generate_sql
from guardrails.sql_validate import ensure_safe
from adapters.registry import get_registry
from formatters.excel import to_excel_bytes
from formatters.csvfmt import to_csv_bytes
from formatters.chart import to_chart_png
from formatters.pptx import to_pptx_bytes

load_dotenv()

app = FastAPI(title="Data Copilot API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

REQUIRE_APPROVAL = (os.getenv("REQUIRE_APPROVAL","true").lower() == "true")

MAX_ROWS = int(os.getenv("MAX_ROWS","200"))

# in-memory pending map: token -> sql
PENDING: Dict[str, str] = {}

class AskBody(BaseModel):
    question: str
    preferred_output: Optional[str] = "table"  # table|excel|csv|ppt|json|chart
    data_refs: Optional[List[str]] = None
    approve: Optional[bool] = False            # set true to auto-run even if REQUIRE_APPROVAL

@app.post("/ask")
def ask(body: AskBody):
    # Temporary safe SQL generation — replace later with AI
    sql = "SELECT * FROM sample_table LIMIT 10"

    # For now, return dummy rows (replace with actual DB fetch)
    sample_data = [
        {"col1": i, "col2": f"row_{i}"} for i in range(1, 11)
    ]

    return {
        "sql": sql,
        "preview": sample_data,
        "rows": len(sample_data),
        "approved": body.approve if hasattr(body, 'approve') else False
    }

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/version")
def version():
    return {"version": app.version}

@app.get("/tables")
def tables():
    return {"tables": list_tables()}

@app.get("/schema/{table}")
def schema(table: str):
    s = get_table_schema(table)
    if not s:
        raise HTTPException(404, f"table not found: {table}")
    return {"table": table, "schema": s}

@app.post("/ingest")
async def ingest(filename: str, f: UploadFile = File(...), sheet: Optional[str] = None):
    table, schema, dq = await ingest_file(f, filename, sheet=sheet)
    return {"table": table, "schema": schema, "dq": dq}

def _run_sql(sql: str, adapter_name: Optional[str] = None) -> Dict[str, Any]:
    # choose adapter
    reg = get_registry()
    # local default: duckdb
    adapter = reg.get("duckdb")
    if adapter_name and adapter_name in reg:
        adapter = reg[adapter_name]

    sql = ensure_safe(sql, default_limit=MAX_ROWS)
    result = adapter.query(sql)
    preview = {"columns": result["columns"], "rows": result["rows"][:10]}
    return {"preview": preview, "rows": result["rows"], "columns": result["columns"]}

@app.post("/ask")
def ask(body: AskBody):
    # 1) decide tool
    intent = route_intent(body.question, data_refs=body.data_refs)

    # 2) generate or pass-through SQL
    sql = generate_sql(body.question, data_refs=body.data_refs)

    # 3) approval gate
    if REQUIRE_APPROVAL and not body.approve:
        token = str(uuid.uuid4())
        PENDING[token] = sql
        return {
            "answer": "SQL requires approval.",
            "citations": [],
            "sql_used": sql,
            "deeplink": "",
            "preview": {},
            "steps": [{"tool": intent}],
            "status": {"state":"needs_approval","notes":"Call /approve with the token to execute."},
            "warnings": [],
            "needed_inputs": [],
            "artifacts": [],
            "pending_token": token,
            "output_format": body.preferred_output
        }

    # 4) execute
    try:
        data = _run_sql(sql)
    except Exception as e:
        return {
            "answer": "",
            "citations": [],
            "sql_used": sql,
            "deeplink": "",
            "preview": {},
            "steps": [{"tool": intent}],
            "status": {"state":"error","notes": str(e)},
            "warnings": [],
            "needed_inputs": [],
            "artifacts": [],
            "output_format": body.preferred_output
        }

    # 5) format outputs
    fmt = (body.preferred_output or "table").lower()
    artifacts = []
    if fmt == "excel":
        artifacts.append({"filename":"answer.xlsx","bytes": to_excel_bytes(data["columns"], data["rows"]).hex()})
    elif fmt == "csv":
        artifacts.append({"filename":"answer.csv","bytes": to_csv_bytes(data["columns"], data["rows"]).hex()})
    elif fmt == "chart":
        artifacts.append({"filename":"chart.png","bytes": to_chart_png(data["columns"], data["rows"]).hex()})
    elif fmt == "ppt":
        artifacts.append({"filename":"answer.pptx","bytes": to_pptx_bytes(data["columns"], data["rows"]).hex()})

    return {
        "answer": f"SQL run with {len(data['rows'])} rows (showing 10).",
        "citations": [],
        "sql_used": sql,
        "deeplink": "",
        "preview": data["preview"],
        "steps": [{"tool": intent}],
        "status": {"state":"ok","notes":""},
        "warnings": [],
        "needed_inputs": [],
        "artifacts": artifacts,
        "output_format": fmt
    }

class ApproveBody(BaseModel):
    token: str
    preferred_output: Optional[str] = "table"

@app.post("/approve")
def approve(body: ApproveBody):
    sql = PENDING.pop(body.token, None)
    if not sql:
        raise HTTPException(404, "Invalid or expired token")
    try:
        data = _run_sql(sql)
    except Exception as e:
        raise HTTPException(400, f"Query failed: {e}")

    fmt = (body.preferred_output or "table").lower()
    artifacts = []
    if fmt == "excel":
        artifacts.append({"filename":"answer.xlsx","bytes": to_excel_bytes(data["columns"], data["rows"]).hex()})
    elif fmt == "csv":
        artifacts.append({"filename":"answer.csv","bytes": to_csv_bytes(data["columns"], data["rows"]).hex()})
    elif fmt == "chart":
        artifacts.append({"filename":"chart.png","bytes": to_chart_png(data["columns"], data["rows"]).hex()})
    elif fmt == "ppt":
        artifacts.append({"filename":"answer.pptx","bytes": to_pptx_bytes(data["columns"], data["rows"]).hex()})

    return {
        "answer": f"Approved and executed. Rows: {len(data['rows'])}.",
        "sql_used": sql,
        "preview": data["preview"],
        "artifacts": artifacts
    }

import os

if __name__ == "__main__":

    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
