import re

FORBIDDEN = [
    " update ", " delete ", " insert ", " merge ", " alter ",
    " drop ", " create ", " grant ", " revoke ", " truncate "
]

def ensure_safe(sql: str, default_limit: int = 200) -> str:
    if not sql or not sql.strip():
        raise ValueError("Empty SQL")

    # Strip comments
    s = re.sub(r"/\*.*?\*/", "", sql, flags=re.S)
    s = re.sub(r"(?m)^\s*--.*$", "", s)
    s = s.strip()

    sl = s.lower().strip()

    # Allow SELECT or WITH (CTEs)
    if not (sl.startswith("select") or sl.startswith("with")):
        raise ValueError("Only SELECT (and WITH ... SELECT) statements are permitted.")

    # Block multiple statements; tolerate a single trailing semicolon
    parts = [p for p in s.split(";") if p.strip()]
    if len(parts) > 1:
        raise ValueError("Multiple statements are blocked.")
    s = parts[0].strip()

    # Block DML/DDL
    sl_pad = f" {s.lower()} "
    if any(tok in sl_pad for tok in FORBIDDEN):
        raise ValueError("Write/DDL statements are blocked.")

    # Ensure LIMIT
    if " limit " not in sl_pad:
        s = s.rstrip() + f"\nLIMIT {default_limit}"
    return s
