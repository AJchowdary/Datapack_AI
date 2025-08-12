import os
from adapters.duckdb_adapter import DuckDBAdapter

_REG = None

def get_registry():
    global _REG
    if _REG is not None:
        return _REG
    _REG = {}
    _REG["duckdb"] = DuckDBAdapter()

    if os.getenv("SNOWFLAKE_ACCOUNT"):
        try:
            from adapters.snowflake_adapter import SnowflakeAdapter
            _REG["snowflake"] = SnowflakeAdapter()
        except Exception:
            pass

    if os.getenv("GCP_PROJECT_ID"):
        try:
            from adapters.bigquery_adapter import BigQueryAdapter
            _REG["bigquery"] = BigQueryAdapter()
        except Exception:
            pass

    if os.getenv("DATABRICKS_TOKEN"):
        try:
            from adapters.databricks_adapter import DatabricksAdapter
            _REG["databricks"] = DatabricksAdapter()
        except Exception:
            pass

    return _REG
