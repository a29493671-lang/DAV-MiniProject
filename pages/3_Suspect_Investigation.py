"""
Page 3: Suspect Investigation — 8 Competing Suspects Evaluated Dynamically.
"""

import streamlit as st
import plotly.express as px
from src.data_loader import get_datasets
from src.data_quality import run_integrity_checks
from src.analytics_engine import group_performance
from src.suspect_engine import evaluate_all_suspects
from src.theme import (
    apply_forensic_theme,
    render_global_filters,
    render_status_badge,
    style_plotly_fig,
    FORENSIC_COLORS,
)

apply_forensic_theme()
st.session_state.setdefault("visited_pages", set()).add("Suspect Investigation")

raw_df, clean_df, _ = get_datasets()
filtered_df = render_global_filters(clean_df)
integrity = run_integrity_checks(raw_df)
suspects = evaluate_all_suspects(filtered_df, integrity)

st.markdown("## 🕵️ Suspect Investigation")
st.caption("Each suspect is evaluated dynamically from the filtered dataset. Statuses reflect statistical evidence, not assumptions.")

# Overview Grid
cols = st.columns(4)
for idx, s in enumerate(suspects):
    with cols[idx % 4]:
        badge = render_status_badge(s["status"])
        st.markdown(
            f"""
            <div class="evidence-card">
                <div style="font-size:0.75rem; color:#9CA3AF;">{s['id']}</div>
                <div style="font-weight:700; font-size:1rem; margin:2px 0 6px 0;">{s['name']}</div>
                {badge}
                <div style="font-size:0.78rem; color:#9CA3AF; margin-top:6px;">Strength: {s['evidence_strength']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("---")
suspect_names = [f"{s['id']}: {s['name']}" for s in suspects]
selected_label = st.selectbox("Select Suspect to Interrogate", suspect_names)
selected = suspects[suspect_names.index(selected_label)]

st.markdown(f"### {selected['id']} — {selected['name']}")
st.markdown(f"**Investigation Question:** {selected['question']}")
st.markdown(f"**Status:** {render_status_badge(selected['status'])} &nbsp;|&nbsp; **Evidence Strength:** {selected['evidence_strength']}", unsafe_allow_html=True)

k_cols = st.columns(len(selected["kpis"]))
for i, (k, v) in enumerate(selected["kpis"].items()):
    k_cols[i].metric(k, v)

st.info(f"**Forensic Finding:** {selected['finding']}")

grp_col = selected.get("group_col")
if grp_col and grp_col in filtered_df.columns and not filtered_df.empty:
    grp_df = group_performance(filtered_df, grp_col)
    if not grp_df.empty:
        c1, c2 = st.columns(2)
        with c1:
            fig_a = px.bar(grp_df, x=grp_col, y="Profit_Margin", color_discrete_sequence=[FORENSIC_COLORS["cyan"]])
            st.plotly_chart(style_plotly_fig(fig_a, f"Profit Margin (%) by {grp_col}"), width="stretch")
        with c2:
            fig_b = px.bar(grp_df, x=grp_col, y="Orders", color_discrete_sequence=[FORENSIC_COLORS["blue"]])
            st.plotly_chart(style_plotly_fig(fig_b, f"Order Volume by {grp_col}"), width="stretch")
