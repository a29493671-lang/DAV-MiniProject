# Data Detective: The Case of the Disappearing Performance

An interactive forensic business analytics and data investigation application built with **Python**, **Streamlit**, **Pandas**, **Plotly**, and **SciPy**.

> **Synthetic Data Disclosure:** NovaMart is a fictional Indian e-commerce company, and `NovaMart_Data_Detective_Raw.csv` is a synthetic dataset created for academic Data Analytics & Visualization.

## Project Architecture

- `app.py` — Streamlit `st.navigation` entrypoint.
- `pages/` — 8 investigation rooms:
  1. `1_Investigation_Control_Room.py` — Case File #047 & baseline KPIs.
  2. `2_Evidence_Room.py` — 8 KPIs, 8 interactive Plotly charts, CSV export.
  3. `3_Suspect_Investigation.py` — 8 competing suspects evaluated dynamically.
  4. `4_Anomaly_Detection_Lab.py` — 10-point integrity audit, IQR/Z-score outliers, searchable records.
  5. `5_Hidden_Pattern_Discovery.py` — Correlation heatmap, relationship explorer, Simpson's paradox check.
  6. `6_Hypothesis_Testing.py` — Formal statistical tests (Welch's t-test, Pearson r, ANOVA).
  7. `7_Investigation_Timeline.py` — Chronological 2024–2026 view & month-by-month ledger.
  8. `8_Final_Verdict.py` — Dynamically computed verdict & 15-section PDF report export.
- `src/` — Modular analytics engine (`data_loader.py`, `data_quality.py`, `analytics_engine.py`, `statistical_tests.py`, `suspect_engine.py`, `report_generator.py`, `theme.py`).
- `data/raw/` — Preserved raw CSV (`NovaMart_Data_Detective_Raw.csv`).
- `data/processed/` — Cleaned dataset (`novamart_cleaned.csv`).
- `data/reports/` — Generated PDF investigation reports.
- `tests/` — Automated `pytest` suite.

## Installation & Execution

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Running Tests

```bash
pytest -v
```
