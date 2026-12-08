"""
Page 2: Evidence Room — Interactive KPIs & 8 Core Forensic Charts.
"""

import streamlit as st
import plotly.express as px
from src.data_loader import get_datasets
from src.analytics_engine import compute_kpis, monthly_trends, group_performance
from src.theme import apply_forensic_theme, render_global_filters, style_plotly_fig, FORENSIC_COLORS

apply_forensic_theme()
st.session_state.setdefault("visited_pages", set()).add("Evidence Room")

_, clean_df, _ = get_datasets()
filtered_df = render_global_filters(clean_df)

st.markdown("## 🗂️ Evidence Room")
st.caption("All metrics and charts below update dynamically from the active investigation filters.")

kpis = compute_kpis(filtered_df)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"INR {kpis['total_revenue']:,.0f}")
c2.metric("Total Profit", f"INR {kpis['total_profit']:,.0f}")
c3.metric("Total Orders", f"{kpis['total_orders']:,}")
c4.metric("Average Order Value", f"INR {kpis['aov']:,.0f}")

c5, c6, c7, c8 = st.columns(4)
c5.metric("Avg Delivery Time", f"{kpis['avg_delivery_days']:.2f} days")
c6.metric("Avg Customer Rating", f"{kpis['avg_rating']:.2f} / 5.0")
c7.metric("Return Rate", f"{kpis['return_rate']:.2f}%")
c8.metric("Profit Margin", f"{kpis['profit_margin']:.2f}%")

if filtered_df.empty:
    st.warning("No records match the current filter selection.")
    st.stop()

m_df = monthly_trends(filtered_df)

col1, col2 = st.columns(2)
with col1:
    fig1 = px.line(m_df, x="YearMonth", y="Revenue", markers=True, color_discrete_sequence=[FORENSIC_COLORS["cyan"]])
    st.plotly_chart(style_plotly_fig(fig1, "1. Monthly Revenue Trend (INR)"), width="stretch")

with col2:
    fig2 = px.line(m_df, x="YearMonth", y="Profit", markers=True, color_discrete_sequence=[FORENSIC_COLORS["green"]])
    st.plotly_chart(style_plotly_fig(fig2, "2. Monthly Profit Trend (INR)"), width="stretch")

col3, col4 = st.columns(2)
with col3:
    fig3 = px.bar(m_df, x="YearMonth", y="Orders", color_discrete_sequence=[FORENSIC_COLORS["blue"]])
    st.plotly_chart(style_plotly_fig(fig3, "3. Monthly Order-Volume Trend"), width="stretch")

with col4:
    reg_df = group_performance(filtered_df, "Region")
    fig4 = px.bar(reg_df, x="Region", y="Revenue", color="Profit_Margin", color_continuous_scale="Blues")
    st.plotly_chart(style_plotly_fig(fig4, "4. Regional Revenue & Margin Comparison"), width="stretch")

col5, col6 = st.columns(2)
with col5:
    cat_df = group_performance(filtered_df, "Product_Category")
    fig5 = px.bar(cat_df, x="Product_Category", y="Profit", color="Profit_Margin", color_continuous_scale="Teal")
    st.plotly_chart(style_plotly_fig(fig5, "5. Product-Category Profit & Margin"), width="stretch")

with col6:
    seg_df = group_performance(filtered_df, "Customer_Type")
    fig6 = px.bar(seg_df, x="Customer_Type", y="Revenue", color="Customer_Type", color_discrete_sequence=[FORENSIC_COLORS["cyan"], FORENSIC_COLORS["blue"], FORENSIC_COLORS["amber"]])
    st.plotly_chart(style_plotly_fig(fig6, "6. Customer-Segment Revenue"), width="stretch")

col7, col8 = st.columns(2)
with col7:
    fig7 = px.line(m_df, x="YearMonth", y="Return_Rate", markers=True, color_discrete_sequence=[FORENSIC_COLORS["red"]])
    st.plotly_chart(style_plotly_fig(fig7, "7. Monthly Return-Rate Trend (%)"), width="stretch")

with col8:
    fig8 = px.line(m_df, x="YearMonth", y="Avg_Delivery_Days", markers=True, color_discrete_sequence=[FORENSIC_COLORS["amber"]])
    st.plotly_chart(style_plotly_fig(fig8, "8. Monthly Avg Delivery Time (Days)"), width="stretch")

st.markdown("---")
st.download_button(
    label="Download Filtered Evidence (CSV)",
    data=filtered_df.to_csv(index=False).encode("utf-8"),
    file_name="novamart_filtered_evidence.csv",
    mime="text/csv",
)
