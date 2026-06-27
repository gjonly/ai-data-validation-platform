"""
app.py
Streamlit UI for the AI Data Validation Platform.
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
from io import BytesIO

from config import SOURCE_DB_URL, REPORTING_DB_URL, TABLES_TO_COMPARE
from db_loader import test_connection
from comparator import (
    compare_row_counts,
    compare_nulls,
    compare_aggregates,
    find_orphaned_records,
)
from ai_explainer import generate_executive_summary, is_ai_enabled


def _to_excel(df: pd.DataFrame) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Results")
    return output.getvalue()


# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Data Validation Platform",
    page_icon="🔍",
    layout="wide",
)

st.title("🔍 AI Data Validation Platform")
st.caption("Compare Source DB vs Reporting DB — row counts, nulls, aggregates, orphans")

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Configuration")

    src_ok, src_msg = test_connection(SOURCE_DB_URL)
    rpt_ok, rpt_msg = test_connection(REPORTING_DB_URL)

    st.markdown("**Source DB**")
    st.success(f"✅ {src_msg}") if src_ok else st.error(f"❌ {src_msg}")

    st.markdown("**Reporting DB**")
    st.success(f"✅ {rpt_msg}") if rpt_ok else st.error(f"❌ {rpt_msg}")

    st.divider()
    st.markdown("**AI Layer**")
    st.success("✅ Gemini enabled") if is_ai_enabled() else st.info("ℹ️ Gemini disabled (Week 3)")

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Row Counts", "🕳️ Null Analysis", "➕ Aggregates", "👻 Orphaned Records"]
)

# ── Tab 1: Row Counts ─────────────────────────────────────────────────────────
with tab1:
    st.subheader("Row Count Comparison")
    if not src_ok or not rpt_ok:
        st.warning("Both databases must be connected to run comparisons.")
    elif st.button("🔄 Run Row Count Check"):
        with st.spinner("Comparing row counts..."):
            df = compare_row_counts(TABLES_TO_COMPARE)
        st.dataframe(df, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        matched = len(df[df["status"] == "✅ MATCH"])
        col1.metric("Tables Checked", len(df))
        col2.metric("Matched", matched)
        col3.metric("Mismatches", len(df) - matched)

        st.divider()
        st.subheader("🤖 AI Executive Summary")
        st.info(generate_executive_summary({"row_counts": df, "tables_checked": TABLES_TO_COMPARE}))

        st.divider()
        st.download_button(
            "📥 Export to Excel", data=_to_excel(df),
            file_name="row_count_comparison.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

# ── Tab 2: Null Analysis ──────────────────────────────────────────────────────
with tab2:
    st.subheader("Null Value Comparison")
    if not src_ok or not rpt_ok:
        st.warning("Both databases must be connected to run comparisons.")
    else:
        selected = st.selectbox("Select table", TABLES_TO_COMPARE, key="null_table")
        if st.button("🔄 Analyze Nulls"):
            with st.spinner(f"Analyzing nulls in {selected}..."):
                try:
                    df = compare_nulls(selected)
                    st.dataframe(df, use_container_width=True)
                    st.download_button(
                        "📥 Export to Excel", data=_to_excel(df),
                        file_name=f"null_analysis_{selected}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )
                except Exception as e:
                    st.error(f"Error: {e}")

# ── Tab 3: Aggregates ─────────────────────────────────────────────────────────
with tab3:
    st.subheader("Aggregate Comparison (SUM / AVG)")
    if not src_ok or not rpt_ok:
        st.warning("Both databases must be connected to run comparisons.")
    else:
        selected = st.selectbox("Select table", TABLES_TO_COMPARE, key="agg_table")
        if st.button("🔄 Compare Aggregates"):
            with st.spinner(f"Comparing aggregates in {selected}..."):
                try:
                    df = compare_aggregates(selected)
                    if df.empty:
                        st.info("No numeric columns found in this table.")
                    else:
                        st.dataframe(df, use_container_width=True)
                        st.download_button(
                            "📥 Export to Excel", data=_to_excel(df),
                            file_name=f"aggregate_comparison_{selected}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        )
                except Exception as e:
                    st.error(f"Error: {e}")

# ── Tab 4: Orphaned Records ───────────────────────────────────────────────────
with tab4:
    st.subheader("Orphaned Records (in Source, missing in Reporting)")
    if not src_ok or not rpt_ok:
        st.warning("Both databases must be connected to run comparisons.")
    else:
        selected = st.selectbox("Select table", TABLES_TO_COMPARE, key="orphan_table")
        join_key = st.text_input("Join key (primary key column)", value="id")
        if st.button("🔄 Find Orphans"):
            with st.spinner(f"Finding orphaned records in {selected}..."):
                try:
                    df = find_orphaned_records(selected, join_key)
                    if df.empty:
                        st.success("✅ No orphaned records found.")
                    else:
                        st.warning(f"⚠️ {len(df)} orphaned records found.")
                        st.dataframe(df, use_container_width=True)
                        st.download_button(
                            "📥 Export to Excel", data=_to_excel(df),
                            file_name=f"orphaned_records_{selected}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        )
                except Exception as e:
                    st.error(f"Error: {e}")
