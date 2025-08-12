import os
from databricks import sql as dbsql

class DatabricksAdapter:
    def __init__(self):
        self.server = os.getenv("DATABRICKS_SERVER_HOSTNAME")
        self.http_path = os.getenv("DATABRICKS_HTTP_PATH")
        self.token = os.getenv("DATABRICKS_TOKEN")
        self.catalog = os.getenv("DATABRICKS_CATALOG")
        self.schema = os.getenv("DATABRICKS_SCHEMA")

    def query(self, sql: str) -> dict:
        with dbsql.connect(server_hostname=self.server, http_path=self.http_path, access_token=self.token) as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                rows = cur.fetchall()
                cols = [c[0] for c in cur.description]
        return {"columns": cols, "rows": rows}

    def list_tables(self) -> list[str]:
        if not (self.catalog and self.schema): return []
        with dbsql.connect(server_hostname=self.server, http_path=self.http_path, access_token=self.token) as conn:
            with conn.cursor() as cur:
                cur.execute(f"SHOW TABLES IN {self.catalog}.{self.schema}")
                rows = cur.fetchall()
        return [r[1].lower() for r in rows]
