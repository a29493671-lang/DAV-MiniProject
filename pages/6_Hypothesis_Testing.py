"""
Page 6: Hypothesis Testing — Formal Statistical Evaluation of Competing Explanations.
"""

import streamlit as st
from src.data_loader import get_datasets
from src.statistical_tests import evaluate_hypotheses
from src.theme import apply_forensic_theme, render_global_filters, render_status_badge

apply_forensic_theme()
st.session_state.setdefault("visited_pages", set()).add("Hypothesis Testing")

_, clean_df, _ = get_datasets()
filtered_df = render_global_filters(clean_df)

st.markdown("## 📐 Hypothesis Testing")
st.caption("All p-values, test statistics, and 95% confidence intervals are computed live from the filtered dataset.")

if filtered_df.empty:
    st.warning("No records match the current filter selection.")
    st.stop()

hypotheses = evaluate_hypotheses(filtered_df)

for h in hypotheses:
    status_label = "Supported" if h["supported"] else "Not Supported"
    badge = render_status_badge(status_label)
    with st.expander(f"{h['id']}: {h['title']} — {status_label}", expanded=True):
        st.markdown(f"**Verdict:** {badge}", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        c1.markdown(f"**Null Hypothesis ($H_0$):** {h['null_hypothesis']}")
        c2.markdown(f"**Alternative Hypothesis ($H_1$):** {h['alt_hypothesis']}")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Test Statistic", h["test_statistic"])
        m2.metric("P-Value", f"{h['p_value']:.4e}")
        m3.metric("Sample Size", h["sample_size"].split("|")[0].strip())
        m4.metric("95% CI / Range", h["ci_95"])

        st.markdown(f"**Statistical Method:** {h['method']}")
        st.success(f"**Interpretation:** {h['interpretation']}")
        st.caption(f"**Limitations:** {h['limitations']}")
