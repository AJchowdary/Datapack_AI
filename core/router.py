import re

CLEAN_WORDS = ["clean","dedupe","join","union","null","missing","profile","quality","fix","merge"]

def route_intent(question: str, data_refs=None) -> str:
    q = (question or "").lower()

    if data_refs:
        if any(w in q for w in CLEAN_WORDS):
            return "FILE"
        return "SQL"

    if any(x in q for x in ["dashboard","open report","view report"]):
        return "DASHBOARD"
    if any(x in q for x in ["what is","define","explain","documentation","kpi"]):
        return "DOCS"
    return "SQL"
