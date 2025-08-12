import os
from google.cloud import bigquery

class BigQueryAdapter:
    def __init__(self):
        self.project = os.getenv("GCP_PROJECT_ID")
        self.location = os.getenv("BQ_LOCATION") or "US"
        self.dataset = os.getenv("BQ_DATASET")
        self.client = bigquery.Client(project=self.project, location=self.location)

    def query(self, sql: str) -> dict:
        job = self.client.query(sql)
        res = job.result()
        cols = [f.name for f in res.schema]
        rows = [tuple(r) for r in res]
        return {"columns": cols, "rows": rows}

    def list_tables(self) -> list[str]:
        if not self.dataset: return []
        return [t.table_id.lower() for t in self.client.list_tables(self.dataset)]
