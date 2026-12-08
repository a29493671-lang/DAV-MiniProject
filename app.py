"""
NovaMart Data Detective: The Case of the Disappearing Performance.
Main Streamlit Entrypoint using st.navigation.
"""

import streamlit as st

st.set_page_config(
    page_title="Data Detective | Case #047 — NovaMart",
    page_icon="🕵️",
    layout="wide",
    initial_sidebar_state="expanded",
)

pages = [
    st.Page("pages/1_Investigation_Control_Room.py", title="Control Room", icon="📁", default=True),
    st.Page("pages/2_Evidence_Room.py", title="Evidence Room", icon="🗂️"),
    st.Page("pages/3_Suspect_Investigation.py", title="Suspect Investigation", icon="🕵️"),
    st.Page("pages/4_Anomaly_Detection_Lab.py", title="Anomaly Detection Lab", icon="🔬"),
    st.Page("pages/5_Hidden_Pattern_Discovery.py", title="Hidden Pattern Discovery", icon="🕸️"),
    st.Page("pages/6_Hypothesis_Testing.py", title="Hypothesis Testing", icon="📐"),
    st.Page("pages/7_Investigation_Timeline.py", title="Investigation Timeline", icon="⏳"),
    st.Page("pages/8_Final_Verdict.py", title="Final Verdict", icon="⚖️"),
]

pg = st.navigation(pages)
pg.run()
