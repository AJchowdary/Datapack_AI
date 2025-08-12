import os
import snowflake.connector as sf

class SnowflakeAdapter:
    def __init__(self):
        self.args = dict(
            user=os.getenv("SNOWFLAKE_USER"),
            password=os.getenv("SNOWFLAKE_PASSWORD"),
            account=os.getenv("SNOWFLAKE_ACCOUNT"),
            warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
            database=os.getenv("SNOWFLAKE_DATABASE"),
            role=os.getenv("SNOWFLAKE_ROLE"),
        )

    def query(self, sql: str) -> dict:
        cn = sf.connect(**self.args)
        cur = cn.cursor()
        try:
            cur.execute(sql)
            rows = cur.fetchall()
            cols = [c[0] for c in cur.description]
        finally:
            cur.close(); cn.close()
        return {"columns": cols, "rows": rows}

    def list_tables(self) -> list[str]:
        q = "select table_name from information_schema.tables where table_schema=current_schema()"
        cn = sf.connect(**self.args)
        cur = cn.cursor()
        try:
            cur.execute(q)
            rows = cur.fetchall()
        finally:
            cur.close(); cn.close()
        return [r[0].lower() for r in rows]
