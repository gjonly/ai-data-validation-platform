"""
comparator.py
Core comparison engine: row counts, null checks, aggregate comparisons,
orphaned record detection between source and reporting databases.
"""

import pandas as pd
from db_loader import get_row_count, load_table, run_query
from config import SOURCE_DB_URL, REPORTING_DB_URL, TABLES_TO_COMPARE


def compare_row_counts(tables: list[str] = None) -> pd.DataFrame:
    """
    Compare row counts between source and reporting DB for each table.
    Returns DataFrame with columns: table, source_count, reporting_count, delta, status
    """
    tables = tables or TABLES_TO_COMPARE
    results = []

    for table in tables:
        try:
            src = get_row_count(SOURCE_DB_URL, table)
            rpt = get_row_count(REPORTING_DB_URL, table)
            delta = src - rpt
            status = "✅ MATCH" if delta == 0 else ("⚠️ SOURCE AHEAD" if delta > 0 else "🔴 REPORTING AHEAD")
            results.append({
                "table": table,
                "source_count": src,
                "reporting_count": rpt,
                "delta": delta,
                "status": status,
            })
        except Exception as e:
            results.append({
                "table": table,
                "source_count": None,
                "reporting_count": None,
                "delta": None,
                "status": f"❌ ERROR: {e}",
            })

    return pd.DataFrame(results)


def compare_nulls(table: str) -> pd.DataFrame:
    """
    For each column in a table, compare null counts between source and reporting.
    Returns DataFrame with columns: column, source_nulls, reporting_nulls, delta
    """
    src_df = load_table(SOURCE_DB_URL, table)
    rpt_df = load_table(REPORTING_DB_URL, table)

    common_cols = list(set(src_df.columns) & set(rpt_df.columns))

    rows = []
    for col in common_cols:
        src_nulls = int(src_df[col].isna().sum())
        rpt_nulls = int(rpt_df[col].isna().sum())
        rows.append({
            "column": col,
            "source_nulls": src_nulls,
            "reporting_nulls": rpt_nulls,
            "delta": src_nulls - rpt_nulls,
        })

    return pd.DataFrame(rows).sort_values("column")


def compare_aggregates(table: str, numeric_cols: list[str] = None) -> pd.DataFrame:
    """
    Compare SUM and AVG of numeric columns between source and reporting.
    Auto-detects numeric columns if not specified.
    """
    src_df = load_table(SOURCE_DB_URL, table)
    rpt_df = load_table(REPORTING_DB_URL, table)

    if numeric_cols is None:
        numeric_cols = list(src_df.select_dtypes(include="number").columns)
        numeric_cols = [c for c in numeric_cols if c in rpt_df.columns]

    rows = []
    for col in numeric_cols:
        rows.append({
            "column": col,
            "metric": "SUM",
            "source_value": round(float(src_df[col].sum()), 4),
            "reporting_value": round(float(rpt_df[col].sum()), 4),
            "pct_diff": _pct_diff(src_df[col].sum(), rpt_df[col].sum()),
        })
        rows.append({
            "column": col,
            "metric": "AVG",
            "source_value": round(float(src_df[col].mean()), 4),
            "reporting_value": round(float(rpt_df[col].mean()), 4),
            "pct_diff": _pct_diff(src_df[col].mean(), rpt_df[col].mean()),
        })

    return pd.DataFrame(rows)


def find_orphaned_records(table: str, join_key: str) -> pd.DataFrame:
    """
    Find records in source that don't exist in reporting (orphaned).
    Returns DataFrame of orphaned rows from source.
    """
    src_df = load_table(SOURCE_DB_URL, table)
    rpt_df = load_table(REPORTING_DB_URL, table)

    if join_key not in src_df.columns or join_key not in rpt_df.columns:
        raise ValueError(f"Join key '{join_key}' not found in both tables.")

    orphaned = src_df[~src_df[join_key].isin(rpt_df[join_key])]
    return orphaned.reset_index(drop=True)


def _pct_diff(a, b) -> str:
    try:
        if b == 0:
            return "N/A"
        diff = abs((a - b) / b) * 100
        return f"{diff:.2f}%"
    except Exception:
        return "N/A"


def run_full_validation(tables: list[str] = None) -> dict:
    tables = tables or TABLES_TO_COMPARE
    return {
        "row_counts": compare_row_counts(tables),
        "tables_checked": tables,
        "errors": [],
    }
