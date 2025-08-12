# Data Copilot — Production-Ready Starter

Quickstart (Windows):
```
cd data-copilot-prod-starter
py -3 -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt

copy .env.example .env
notepad .env   :: add your OPENAI_API_KEY if you have one

python -m uvicorn app:app --reload
```
Open: http://127.0.0.1:8000/docs
