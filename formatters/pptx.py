from pptx import Presentation
from pptx.util import Inches
import pandas as pd
from io import BytesIO

def to_pptx_bytes(columns, rows) -> bytes:
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    title = slide.shapes.title or slide.shapes.add_textbox(Inches(1), Inches(0.5), Inches(8), Inches(1))
    title.text = "Data Copilot Result"

    df = pd.DataFrame(rows, columns=columns)
    n_rows = min(len(df), 10) + 1
    n_cols = min(len(columns), 6)
    left, top, width, height = Inches(0.5), Inches(1.5), Inches(9), Inches(0.8 + 0.3*n_rows)
    table = slide.shapes.add_table(rows=n_rows, cols=n_cols, left=left, top=top, width=width, height=height).table
    for j in range(n_cols):
        table.cell(0, j).text = str(columns[j])
    for i in range(1, n_rows):
        for j in range(n_cols):
            table.cell(i, j).text = str(df.iat[i-1, j])

    bio = BytesIO()
    prs.save(bio)
    return bio.getvalue()
