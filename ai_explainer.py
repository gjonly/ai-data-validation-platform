"""
ai_explainer.py
Week 3: Gemini AI layer for root cause analysis and executive summaries.
Currently STUBBED — returns placeholder text until Week 3 implementation.
"""

from config import GEMINI_API_KEY


def is_ai_enabled() -> bool:
    return bool(GEMINI_API_KEY)


def explain_discrepancy(table: str, metric: str, source_val, reporting_val) -> str:
    """[STUB — Week 3] Plain-English root cause from Gemini."""
    if not is_ai_enabled():
        return "⚙️ AI explanation unavailable — set GEMINI_API_KEY in .env to enable."
    return f"[Week 3 placeholder] Discrepancy in {table}.{metric}: source={source_val}, reporting={reporting_val}."


def generate_executive_summary(validation_results: dict) -> str:
    """[STUB — Week 3] Executive summary of the full validation run."""
    if not is_ai_enabled():
        return "⚙️ AI summary unavailable — set GEMINI_API_KEY in .env to enable."

    row_counts = validation_results.get("row_counts")
    tables = validation_results.get("tables_checked", [])
    mismatches = 0
    if row_counts is not None:
        mismatches = len(row_counts[row_counts["status"] != "✅ MATCH"])

    return (
        f"[Week 3 placeholder] Validated {len(tables)} tables. "
        f"{mismatches} row count mismatches detected. "
        "Full AI-generated executive summary coming in Week 3."
    )
