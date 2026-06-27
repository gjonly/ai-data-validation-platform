import os
from dotenv import load_dotenv

load_dotenv()

# Source DB (operational PostgreSQL — use SQLite for local dev)
SOURCE_DB_URL = os.getenv("SOURCE_DB_URL", "sqlite:///source.db")

# Reporting DB (analytics PostgreSQL — use SQLite for local dev)
REPORTING_DB_URL = os.getenv("REPORTING_DB_URL", "sqlite:///reporting.db")

# Google Gemini API key (Week 3 — leave blank for now)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Comma-separated table names to compare
TABLES_TO_COMPARE = os.getenv(
    "TABLES_TO_COMPARE", "orders,users,transactions"
).split(",")
