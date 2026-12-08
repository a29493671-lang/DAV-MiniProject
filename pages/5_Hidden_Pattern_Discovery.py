"""
Page 5: Hidden Pattern Discovery — Correlations, Segment Interactions & Simpson's Paradox.
"""

import streamlit as st
import plotly.express as px
from src.data_loader import get_datasets
from src.analytics_engine import group_performance
from src.statistical_tests import compute_correlation_matrix, check_simpsons_paradox
from src.theme import apply_forensic_theme, render_global_filters, style_plotly_fig, FORENSIC_COLORS

apply_forensic_theme()
st.session_state.setdefault("visited_pages", set()).add("Hidden Pattern Discovery")

_, clean_df, _ = get_datasets()
filtered_df = render_global_filters(clean_df)

st.markdown("## 🕸️ Hidden Pattern Discovery")
st.warning(
    "**Methodological Note — Correlation != Causation:** Observed statistical relationships below "
    "indicate co-movement in the data, not proof of causal mechanisms. Confounding variables (such as product category, "
    "seasonality, or customer type) may drive both metrics simultaneously."
)

if filtered_df.empty:
    st.warning("No records match the current filter selection.")
    st.stop()

st.markdown("### 1. Numeric Correlation Matrix")
corr_mat = compute_correlation_matrix(filtered_df)
if not corr_mat.empty:
    fig_corr = px.imshow(
        corr_mat,
        text_auto=True,
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
    )
    st.plotly_chart(style_plotly_fig(fig_corr, "Pearson Correlation Heatmap", height=480), width="stretch")

st.markdown("### 2. Interactive Relationship Explorer")
rel_choice = st.selectbox(
    "Select Relationship to Investigate",
    [
        "Delivery Time vs Customer Rating",
        "Delivery Time vs Return Rate",
        "Discounts vs Profit Margin",
        "Marketing Channels vs Revenue & Margin",
        "Product Categories vs Profitability",
        "Customer Types vs Purchasing Behaviour",
    ],
)

if rel_choice == "Delivery Time vs Customer Rating":
    del_grp = filtered_df.groupby("Delivery_Days", as_index=False).agg(Avg_Rating=("Customer_Rating", "mean"), Orders=("Order_ID", "nunique"))
    fig = px.scatter(del_grp, x="Delivery_Days", y="Avg_Rating", size="Orders", trendline="ols" if len(del_grp) > 2 else None, color_discrete_sequence=[FORENSIC_COLORS["cyan"]])
    st.plotly_chart(style_plotly_fig(fig, "Delivery Days vs Average Customer Rating"), width="stretch")

elif rel_choice == "Delivery Time vs Return Rate":
    del_ret = filtered_df.groupby("Delivery_Days", as_index=False).agg(Return_Rate=("Returned", lambda s: (s == "Yes").mean() * 100), Orders=("Order_ID", "nunique"))
    fig = px.line(del_ret, x="Delivery_Days", y="Return_Rate", markers=True, color_discrete_sequence=[FORENSIC_COLORS["red"]])
    st.plotly_chart(style_plotly_fig(fig, "Delivery Days vs Return Rate (%)"), width="stretch")

elif rel_choice == "Discounts vs Profit Margin":
    disc_grp = filtered_df.groupby("Discount_Percent", as_index=False).agg(Avg_Margin=("Profit_Margin", "mean"), Orders=("Order_ID", "nunique"))
    fig = px.bar(disc_grp, x="Discount_Percent", y="Avg_Margin", color="Avg_Margin", color_continuous_scale="RdYlGn")
    st.plotly_chart(style_plotly_fig(fig, "Discount Percent vs Average Profit Margin (%)"), width="stretch")

elif rel_choice == "Marketing Channels vs Revenue & Margin":
    mc_df = group_performance(filtered_df, "Marketing_Channel")
    fig = px.scatter(mc_df, x="Revenue", y="Profit_Margin", size="Orders", color="Marketing_Channel", text="Marketing_Channel")
    st.plotly_chart(style_plotly_fig(fig, "Marketing Channels: Revenue vs Profit Margin (%)"), width="stretch")

elif rel_choice == "Product Categories vs Profitability":
    cat_df = group_performance(filtered_df, "Product_Category")
    fig = px.scatter(cat_df, x="Revenue", y="Profit_Margin", size="Orders", color="Product_Category", text="Product_Category")
    st.plotly_chart(style_plotly_fig(fig, "Product Categories: Revenue vs Profit Margin (%)"), width="stretch")

else:
    ct_df = group_performance(filtered_df, "Customer_Type")
    fig = px.bar(ct_df, x="Customer_Type", y="AOV", color="Profit_Margin", color_continuous_scale="Blues")
    st.plotly_chart(style_plotly_fig(fig, "Customer Type: Average Order Value & Margin"), width="stretch")

st.markdown("### 3. Simpson's Paradox Screening")
paradox = check_simpsons_paradox(filtered_df)
if paradox["paradox_detected"]:
    st.error("Simpson's Paradox Detected! Aggregate correlation reverses direction within subgroups:")
    for f in paradox["findings"]:
        st.write(f"**{f['x']} vs {f['y']}** — Overall `r = {f['overall_r']}`, but reverses in `{f['subgroup']}` for: {', '.join(f['reversed_groups'])}")
        st.json(f["subgroup_corrs"])
else:
    st.info("No Simpson's Paradox (aggregate-to-subgroup sign reversal) was detected in the current filtered dataset.")
