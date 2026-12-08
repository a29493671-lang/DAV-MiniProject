"""
Page 4: Anomaly Detection Lab — Data Quality Audit & Statistical Outlier Analysis.
"""

import streamlit as st
import plotly.express as px
import pandas as pd
from src.data_loader import get_datasets
from src.data_quality import run_integrity_checks
from src.theme import apply_forensic_theme, render_global_filters, style_plotly_fig, FORENSIC_COLORS

apply_forensic_theme()
st.session_state.setdefault("visited_pages", set()).add("Anomaly Detection Lab")

raw_df, clean_df, cleaning_log = get_datasets()
filtered_df = render_global_filters(clean_df)
integrity = run_integrity_checks(raw_df)

st.markdown("## 🔬 Anomaly Detection Lab")
st.caption("10-point dataset integrity audit, IQR & Z-score outlier screening, and suspicious record inspection.")

tab1, tab2, tab3, tab4 = st.tabs([
    "1. Integrity & Missingness",
    "2. Duplicates & Consistency",
    "3. Outliers (IQR & Z-Score)",
    "4. Inspect Suspicious Records",
])

with tab1:
    st.markdown("### Missing-Value Audit (Raw Dataset)")
    miss_df = integrity["missing_values"]
    if miss_df.empty:
        st.success("No missing values detected.")
    else:
        st.dataframe(miss_df, width="stretch")
        fig_miss = px.bar(miss_df, x="Column", y="Missing_Percent", color_discrete_sequence=[FORENSIC_COLORS["amber"]])
        st.plotly_chart(style_plotly_fig(fig_miss, "Missing Value Percentage by Column"), width="stretch")

    st.markdown("### Impossible / Invalid Values & Formula Checks")
    c1, c2, c3 = st.columns(3)
    c1.metric("Invalid Dates", integrity["invalid_dates"])
    c2.metric("Revenue Formula Mismatches", integrity["revenue_mismatches"])
    c3.metric("Profit Formula Mismatches", integrity["profit_mismatches"])
    st.json(integrity["impossible_values"])

with tab2:
    st.markdown("### Duplicate Transaction Analysis")
    dupes = integrity["duplicates"]
    d1, d2 = st.columns(2)
    d1.metric("Exact Duplicate Rows", dupes["exact_duplicate_rows"])
    d2.metric("Duplicate Order_IDs", dupes["duplicate_order_ids"])
    if not dupes["duplicate_sample"].empty:
        st.dataframe(dupes["duplicate_sample"], width="stretch")

    st.markdown("### Categorical & Logical Consistency")
    st.write("**Categorical Inconsistencies:**", integrity["categorical_inconsistencies"] or "None detected")
    st.write("**Logical Relationship Checks:**", integrity["logical_issues"] or "None detected")

with tab3:
    st.markdown("### Statistical Outlier Detection (IQR & Z-Score > 3)")
    st.info(
        "**Forensic Distinction:** Statistical outliers (e.g. high-value Corporate or bulk orders) are **not** automatically "
        "data errors. We flag them for inspection rather than deleting them."
    )
    out_df = integrity["outliers"]
    if not out_df.empty:
        st.dataframe(out_df, width="stretch")

    col_choice = st.selectbox("Select Numeric Variable for Distribution & Box Plot", ["Revenue", "Profit", "Delivery_Days", "Discount_Percent", "Unit_Price"])
    if col_choice in filtered_df.columns and not filtered_df.empty:
        c1, c2 = st.columns(2)
        with c1:
            fig_box = px.box(filtered_df, y=col_choice, color_discrete_sequence=[FORENSIC_COLORS["cyan"]])
            st.plotly_chart(style_plotly_fig(fig_box, f"Box Plot: {col_choice}"), width="stretch")
        with c2:
            fig_hist = px.histogram(filtered_df, x=col_choice, nbins=40, color_discrete_sequence=[FORENSIC_COLORS["blue"]])
            st.plotly_chart(style_plotly_fig(fig_hist, f"Distribution: {col_choice}"), width="stretch")

with tab4:
    st.markdown("### Searchable Unusual & Extreme Records")
    anomaly_type = st.radio(
        "Filter Anomaly Type",
        ["High-Value Revenue Outliers (IQR)", "Negative Profit Orders", "Extreme Delivery Times (>10 days)"],
        horizontal=True,
    )
    if anomaly_type == "High-Value Revenue Outliers (IQR)" and "Is_Revenue_Outlier" in filtered_df.columns:
        sub = filtered_df[filtered_df["Is_Revenue_Outlier"]]
    elif anomaly_type == "Negative Profit Orders":
        sub = filtered_df[filtered_df["Profit"] < 0]
    else:
        sub = filtered_df[filtered_df["Delivery_Days"] > 10]

    search_q = st.text_input("Search by Order_ID, Customer_ID, City, or Product")
    if search_q:
        mask = (
            sub["Order_ID"].astype(str).str.contains(search_q, case=False, na=False)
            | sub["Customer_ID"].astype(str).str.contains(search_q, case=False, na=False)
            | sub["City"].astype(str).str.contains(search_q, case=False, na=False)
            | sub["Product"].astype(str).str.contains(search_q, case=False, na=False)
        )
        sub = sub[mask]

    st.write(f"Showing {min(len(sub), 200)} of {len(sub):,} matching records:")
    st.dataframe(sub.head(200), width="stretch")
