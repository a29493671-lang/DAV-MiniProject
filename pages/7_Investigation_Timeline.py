"""
Page 7: The Investigation Timeline — Chronological Performance (2024-2026).
"""

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from src.data_loader import get_datasets
from src.analytics_engine import monthly_trends
from src.theme import apply_forensic_theme, render_global_filters, FORENSIC_COLORS

apply_forensic_theme()
st.session_state.setdefault("visited_pages", set()).add("Investigation Timeline")

_, clean_df, _ = get_datasets()
filtered_df = render_global_filters(clean_df)

st.markdown("## ⏳ The Investigation Timeline (2024–2026)")
st.caption("Chronological reconstruction of NovaMart's revenue, profit, delivery, rating, and return shifts.")

if filtered_df.empty:
    st.warning("No records match the current filter selection.")
    st.stop()

m_df = monthly_trends(filtered_df)

fig = make_subplots(
    rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.06,
    subplot_titles=("Revenue & Profit (INR)", "Avg Delivery Days & Return Rate (%)", "Avg Customer Rating"),
)
fig.add_trace(go.Scatter(x=m_df["YearMonth"], y=m_df["Revenue"], name="Revenue", line=dict(color=FORENSIC_COLORS["cyan"])), row=1, col=1)
fig.add_trace(go.Scatter(x=m_df["YearMonth"], y=m_df["Profit"], name="Profit", line=dict(color=FORENSIC_COLORS["green"])), row=1, col=1)
fig.add_trace(go.Scatter(x=m_df["YearMonth"], y=m_df["Avg_Delivery_Days"], name="Avg Delivery Days", line=dict(color=FORENSIC_COLORS["amber"])), row=2, col=1)
fig.add_trace(go.Scatter(x=m_df["YearMonth"], y=m_df["Return_Rate"], name="Return Rate (%)", line=dict(color=FORENSIC_COLORS["red"])), row=2, col=1)
fig.add_trace(go.Scatter(x=m_df["YearMonth"], y=m_df["Avg_Rating"], name="Avg Rating", line=dict(color=FORENSIC_COLORS["blue"])), row=3, col=1)

fig.update_layout(
    height=720,
    paper_bgcolor="#111827",
    plot_bgcolor="#0B0F17",
    font=dict(color="#D1D5DB"),
    margin=dict(l=40, r=20, t=45, b=40),
)
st.plotly_chart(fig, width="stretch")

# Flagged anomaly months (Profit Margin < mean - 1.5*std)
mean_m = m_df["Profit_Margin"].mean()
std_m = m_df["Profit_Margin"].std()
flagged = m_df[m_df["Profit_Margin"] < (mean_m - 1.5 * std_m)]
if not flagged.empty:
    st.warning(f"**Flagged Investigation Periods (Profit Margin > 1.5 SD below mean):** {', '.join(flagged['YearMonth'].tolist())}")

st.markdown("### Month-by-Month Forensic Ledger")
sel_month = st.selectbox("Inspect Specific Month", m_df["YearMonth"].tolist())
row = m_df[m_df["YearMonth"] == sel_month].iloc[0]
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Revenue", f"INR {row['Revenue']:,.0f}")
c2.metric("Profit", f"INR {row['Profit']:,.0f}")
c3.metric("Profit Margin", f"{row['Profit_Margin']:.2f}%")
c4.metric("Avg Delivery", f"{row['Avg_Delivery_Days']:.2f}d")
c5.metric("Return Rate", f"{row['Return_Rate']:.2f}%")
