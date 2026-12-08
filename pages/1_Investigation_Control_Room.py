"""
Page 1: Investigation Control Room (Case File #047).
"""

import streamlit as st
from src.data_loader import get_datasets, get_schema_summary
from src.analytics_engine import compute_kpis
from src.theme import apply_forensic_theme

apply_forensic_theme()
st.session_state.setdefault("visited_pages", set()).add("Control Room")

raw_df, clean_df, _ = get_datasets()
schema = get_schema_summary(raw_df)
kpis = compute_kpis(clean_df)

st.markdown(
    """
    <div class="case-banner">
        <div class="case-tag">CASE FILE #047 &nbsp;|&nbsp; INVESTIGATION STATUS: OPEN</div>
        <h1 style="margin: 0.25rem 0 0.4rem 0; font-size: 1.9rem;">THE CASE OF THE DISAPPEARING PERFORMANCE</h1>
        <p style="color: #9CA3AF; margin: 0;">
            <strong>Company:</strong> NovaMart &nbsp;&bull;&nbsp;
            <strong>Industry:</strong> E-Commerce (India) &nbsp;&bull;&nbsp;
            <strong>Dataset:</strong> Synthetic Forensic Simulation
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

col1, col2 = st.columns([2, 1])
with col1:
    st.markdown("### Case Summary")
    st.write(
        "NovaMart management has reported a concerning decline in overall business performance. "
        "The initial executive assumption is simple: **'Customers have stopped buying products.'** "
        "However, early ledger reviews suggest the story may be more complex."
    )
    st.markdown("### Investigation Objective")
    st.write(
        "Examine 50,000+ transaction records, audit data integrity, test eight competing suspects, "
        "screen for statistical anomalies and hidden patterns, and deliver an evidence-based verdict "
        "on what actually happened to NovaMart's performance."
    )
    st.info(
        "**Synthetic Data Disclosure:** NovaMart is a fictional company and `NovaMart_Data_Detective_Raw.csv` "
        "is a synthetic dataset created for academic Data Analytics & Visualization."
    )

with col2:
    st.markdown("### Dataset Coverage")
    st.metric("Raw Transactions", f"{schema['row_count']:,}")
    st.metric("Unique Customers", f"{schema['unique_customers']:,}")
    st.metric("Date Range", f"{schema['date_min']} to {schema['date_max']}")
    st.write(f"**Regions ({len(schema['regions'])}):** {', '.join(schema['regions'])}")

st.markdown("---")
st.markdown("### Initial Business Performance Indicators (Baseline)")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Revenue", f"INR {kpis['total_revenue']:,.0f}")
m2.metric("Total Profit", f"INR {kpis['total_profit']:,.0f}")
m3.metric("Profit Margin", f"{kpis['profit_margin']:.2f}%")
m4.metric("Total Orders", f"{kpis['total_orders']:,}")

m5, m6, m7, m8 = st.columns(4)
m5.metric("Avg Order Value", f"INR {kpis['aov']:,.0f}")
m6.metric("Avg Delivery Time", f"{kpis['avg_delivery_days']:.2f} days")
m7.metric("Avg Customer Rating", f"{kpis['avg_rating']:.2f} / 5.0")
m8.metric("Return Rate", f"{kpis['return_rate']:.2f}%")

st.markdown("---")
if st.button("START INVESTIGATION", type="primary", width="stretch"):
    st.switch_page("pages/2_Evidence_Room.py")
