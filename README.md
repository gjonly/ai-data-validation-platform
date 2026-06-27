# AI Data Validation Platform

A Python/Streamlit tool for comparing data between a Source DB and Reporting DB — detecting row count discrepancies, null anomalies, aggregate mismatches, and orphaned records. Week 3 adds a Gemini AI layer for plain-English root cause analysis.

## Tech Stack
- Python 3.11+, Streamlit, pandas, SQLAlchemy
- PostgreSQL (prod) / SQLite (local dev)
- Google Gemini API (Week 3)

## Quick Start (Local Dev with SQLite)

```bash
cd ai-data-validation-platform
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python seed_test_db.py
streamlit run app.py
```

Open http://localhost:8501

## Features

| Feature | Status |
|---|---|
| Row count comparison | ✅ Week 1 |
| Null value analysis | ✅ Week 1 |
| Aggregate comparison (SUM/AVG) | ✅ Week 1 |
| Orphaned record detection | ✅ Week 1 |
| Excel export | ✅ Week 1 |
| Gemini AI root cause analysis | 🔜 Week 3 |
| Executive summary generation | 🔜 Week 3 |
