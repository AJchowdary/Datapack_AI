import pandas as pd
from io import BytesIO

def to_excel_bytes(columns, rows) -> bytes:
    df = pd.DataFrame(rows, columns=columns)
    bio = BytesIO()
    with pd.ExcelWriter(bio, engine="xlsxwriter") as xw:
        df.to_excel(xw, index=False, sheet_name="Answer")
    return bio.getvalue()
