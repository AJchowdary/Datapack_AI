import pandas as pd
from io import BytesIO
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def to_chart_png(columns, rows) -> bytes:
    df = pd.DataFrame(rows, columns=columns)
    if len(columns) >= 2:
        x, y = columns[0], columns[1]
        plt.figure()
        df.plot(x=x, y=y, kind="bar")
        bio = BytesIO()
        plt.savefig(bio, format="png", bbox_inches="tight")
        plt.close()
        return bio.getvalue()
    plt.figure()
    bio = BytesIO()
    plt.savefig(bio, format="png", bbox_inches="tight")
    plt.close()
    return bio.getvalue()
