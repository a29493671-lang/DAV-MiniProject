"""
Dark Forensic Investigation Room Theme & Global Filter Controls.
"""

from typing import Tuple, Dict, Any
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

FORENSIC_COLORS = {
    "bg": "#0B0F17",
    "panel": "#111827",
    "border": "#1F2937",
    "cyan": "#38BDF8",
    "blue": "#3B82F6",
    "red": "#EF4444",
    "amber": "#F59E0B",
    "green": "#10B981",
    "text": "#F3F4F6",
    "muted": "#9CA3AF",
}


def apply_forensic_theme():
    """Inject restrained, professional dark forensic CSS."""
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #0B0F17;
            color: #F3F4F6;
        }
        [data-testid="stSidebar"] {
            background-color: #0F172A;
            border-right: 1px solid #1E293B;
        }
        .case-banner {
            background-color: #111827;
            border: 1px solid #1E293B;
            border-left: 4px solid #38BDF8;
            padding: 1.25rem 1.5rem;
            border-radius: 6px;
            margin-bottom: 1.25rem;
        }
        .case-tag {
            color: #38BDF8;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
        }
        .evidence-card {
            background-color: #111827;
            border: 1px solid #1F2937;
            padding: 1rem 1.2rem;
            border-radius: 6px;
            margin-bottom: 0.75rem;
        }
        .badge-supported {
            background-color: rgba(239, 68, 68, 0.15);
            color: #F87171;
            border: 1px solid rgba(239, 68, 68, 0.4);
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
        }
        .badge-weak {
            background-color: rgba(245, 158, 11, 0.15);
            color: #FBBF24;
            border: 1px solid rgba(245, 158, 11, 0.4);
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
        }
        .badge-not-supported {
            background-color: rgba(16, 185, 129, 0.15);
            color: #34D399;
            border: 1px solid rgba(16, 185, 129, 0.4);
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_plotly_fig(fig: go.Figure, title: str = "", height: int = 380) -> go.Figure:
    """Apply consistent dark forensic styling to Plotly figures."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="#F3F4F6")),
        paper_bgcolor="#111827",
        plot_bgcolor="#0B0F17",
        font=dict(color="#D1D5DB", size=12),
        height=height,
        margin=dict(l=40, r=20, t=45, b=40),
        xaxis=dict(gridcolor="#1F2937", zerolinecolor="#374151"),
        yaxis=dict(gridcolor="#1F2937", zerolinecolor="#374151"),
        legend=dict(bgcolor="rgba(17,24,39,0.8)", bordercolor="#1F2937", borderwidth=1),
    )
    return fig


def render_status_badge(status: str) -> str:
    """Return HTML badge for suspect/hypothesis status."""
    if status == "Supported":
        return f'<span class="badge-supported">{status}</span>'
    if status in ("Weak Evidence", "Under Investigation"):
        return f'<span class="badge-weak">{status}</span>'
    return f'<span class="badge-not-supported">{status}</span>'


def render_global_filters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Render global investigation filters in the sidebar and return the filtered DataFrame.
    Includes Reset Filters button and Investigation Progress indicator.
    """
    st.sidebar.markdown("### 🔍 Investigation Filters")

    if st.sidebar.button("Reset All Filters", width="stretch"):
        for k in ["filter_dates", "filter_regions", "filter_categories", "filter_cust_types", "filter_channels"]:
            if k in st.session_state:
                del st.session_state[k]
        st.rerun()

    filtered = df.copy()

    if "Order_Date" in df.columns and not df["Order_Date"].dropna().empty:
        min_d = df["Order_Date"].min().date()
        max_d = df["Order_Date"].max().date()
        date_range = st.sidebar.date_input(
            "Date Range",
            value=(min_d, max_d),
            min_value=min_d,
            max_value=max_d,
            key="filter_dates",
        )
        if isinstance(date_range, tuple) and len(date_range) == 2:
            filtered = filtered[
                (filtered["Order_Date"].dt.date >= date_range[0])
                & (filtered["Order_Date"].dt.date <= date_range[1])
            ]

    if "Region" in df.columns:
        regions = sorted(df["Region"].dropna().unique().tolist())
        sel_regions = st.sidebar.multiselect("Region", regions, default=regions, key="filter_regions")
        if sel_regions:
            filtered = filtered[filtered["Region"].isin(sel_regions)]

    if "Product_Category" in df.columns:
        cats = sorted(df["Product_Category"].dropna().unique().tolist())
        sel_cats = st.sidebar.multiselect("Product Category", cats, default=cats, key="filter_categories")
        if sel_cats:
            filtered = filtered[filtered["Product_Category"].isin(sel_cats)]

    if "Customer_Type" in df.columns:
        ctypes = sorted(df["Customer_Type"].dropna().unique().tolist())
        sel_ctypes = st.sidebar.multiselect("Customer Type", ctypes, default=ctypes, key="filter_cust_types")
        if sel_ctypes:
            filtered = filtered[filtered["Customer_Type"].isin(sel_ctypes)]

    if "Marketing_Channel" in df.columns:
        channels = sorted(df["Marketing_Channel"].dropna().unique().tolist())
        sel_channels = st.sidebar.multiselect("Marketing Channel", channels, default=channels, key="filter_channels")
        if sel_channels:
            filtered = filtered[filtered["Marketing_Channel"].isin(sel_channels)]

    st.sidebar.markdown("---")
    visited = st.session_state.get("visited_pages", set())
    progress = min(len(visited) / 8.0, 1.0)
    st.sidebar.markdown(f"**Investigation Progress:** {len(visited)}/8 Rooms")
    st.sidebar.progress(progress)
    st.sidebar.caption(f"Active records: {len(filtered):,} / {len(df):,}")

    return filtered
