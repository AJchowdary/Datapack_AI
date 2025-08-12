import pandas as pd

def to_csv_bytes(columns, rows) -> bytes:
    df = pd.DataFrame(rows, columns=columns)
    return df.to_csv(index=False).encode("utf-8")
