"""
Page 8: The Final Verdict — Dynamically Computed Executive Summary & PDF Report Export.
"""

from pathlib import Path
import streamlit as st
from src.data_loader import get_datasets, get_schema_summary, PROJECT_ROOT
from src.data_quality import run_integrity_checks
from src.analytics_engine import compute_kpis
from src.suspect_engine import evaluate_all_suspects
from src.statistical_tests import evaluate_hypotheses
from src.report_generator import generate_pdf_report
from src.theme import apply_forensic_theme, render_global_filters, render_status_badge

apply_forensic_theme()
st.session_state.setdefault("visited_pages", set()).add("Final Verdict")

raw_df, clean_df, cleaning_log = get_datasets()
filtered_df = render_global_filters(clean_df)

st.markdown("## ⚖️ The Final Verdict")
st.caption("Evidence-based conclusion computed dynamically from the active dataset.")

if filtered_df.empty:
    st.warning("No records match the current filter selection.")
    st.stop()

schema = get_schema_summary(raw_df)
kpis = compute_kpis(filtered_df)
integrity = run_integrity_checks(raw_df)
suspects = evaluate_all_suspects(filtered_df, integrity)
hypotheses = evaluate_hypotheses(filtered_df)

supported_suspects = [s for s in suspects if s["status"] == "Supported"]
supported_hyps = [h for h in hypotheses if h["supported"]]

# Dynamically build verdict summary
demand_suspect = next((s for s in suspects if s["id"] == "Suspect 01"), None)
demand_note = (
    f"Management's initial assumption ('Customers have stopped buying') is **{demand_suspect['status']}** "
    f"({demand_suspect['finding']})."
    if demand_suspect
    else ""
)

top_drivers = ", ".join([s["name"] for s in supported_suspects]) if supported_suspects else "No single factor reached strong support"
verdict_summary = (
    f"{demand_note} Across the 8 suspects investigated, the strongest evidence points to: **{top_drivers}**. "
    f"Overall, {len(supported_hyps)} of {len(hypotheses)} formal statistical hypotheses were supported at alpha = 0.05."
)

st.markdown(
    f"""
    <div class="case-banner">
        <div class="case-tag">CASE FILE #047 &nbsp;|&nbsp; FINAL EXECUTIVE VERDICT</div>
        <p style="margin: 0.5rem 0 0 0; font-size: 1.05rem;">{verdict_summary}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

c1, c2 = st.columns(2)
with c1:
    st.markdown("### Suspects Summary")
    for s in suspects:
        st.markdown(f"- **{s['id']} ({s['name']}):** {render_status_badge(s['status'])} — {s['finding']}", unsafe_allow_html=True)

with c2:
    st.markdown("### Hypotheses Summary")
    for h in hypotheses:
        lbl = "Supported" if h["supported"] else "Not Supported"
        st.markdown(f"- **{h['id']} ({h['title']}):** {render_status_badge(lbl)} (p = `{h['p_value']:.4e}`)", unsafe_allow_html=True)

recommendations = [
    "Audit discounting policies in low-margin categories and cap excessive promotional discounts.",
    "Optimize logistics & courier SLAs to reduce delivery times and protect customer ratings.",
    "Investigate top return reasons and implement pre-shipment quality checks.",
    "Enforce input validation at checkout/CRM to eliminate missing Age_Group, Marketing_Channel, and duplicate Order_IDs.",
]

st.markdown("### Business Recommendations")
for r in recommendations:
    st.markdown(f"- {r}")

st.markdown("---")
st.markdown("### Export Formal Investigation Report (PDF)")
report_path = PROJECT_ROOT / "data" / "reports" / "NovaMart_Investigation_Report.pdf"
if st.button("Generate PDF Investigation Report", type="primary"):
    generate_pdf_report(
        output_path=report_path,
        schema=schema,
        kpis=kpis,
        suspects=suspects,
        hypotheses=hypotheses,
        cleaning_log=cleaning_log,
        verdict_summary=verdict_summary.replace("**", ""),
        recommendations=recommendations,
    )
    st.success(f"Report generated at `{report_path}`")

if report_path.exists():
    with open(report_path, "rb") as f:
        st.download_button(
            label="Download NovaMart Investigation Report (PDF)",
            data=f.read(),
            file_name="NovaMart_Investigation_Report.pdf",
            mime="application/pdf",
        )
