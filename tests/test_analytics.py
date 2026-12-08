"""
Automated unit and integration tests for NovaMart Data Detective.
"""

from pathlib import Path
import pandas as pd
import pytest

from src.data_loader import load_raw_data, get_schema_summary, RAW_DATA_PATH
from src.data_quality import run_integrity_checks, clean_dataset
from src.analytics_engine import compute_kpis, monthly_trends
from src.statistical_tests import evaluate_hypotheses, check_simpsons_paradox
from src.suspect_engine import evaluate_all_suspects
from src.report_generator import generate_pdf_report


def test_raw_csv_loads():
    df = load_raw_data(RAW_DATA_PATH)
    assert len(df) > 50000
    assert "Order_ID" in df.columns
    assert "Revenue" in df.columns


def test_integrity_checks_and_cleaning():
    raw_df = load_raw_data(RAW_DATA_PATH)
    report = run_integrity_checks(raw_df)
    assert report["duplicates"]["exact_duplicate_rows"] == 25
    assert report["invalid_dates"] == 0

    clean_df, log = clean_dataset(raw_df)
    assert len(clean_df) == len(raw_df) - 25
    assert "Is_Revenue_Outlier" in clean_df.columns
    assert len(log["steps"]) > 0


def test_kpi_calculations():
    sample = pd.DataFrame({
        "Order_ID": ["O1", "O2"],
        "Customer_ID": ["C1", "C2"],
        "Quantity": [2, 1],
        "Revenue": [1000.0, 500.0],
        "Profit": [200.0, 100.0],
        "Delivery_Days": [3, 7],
        "Customer_Rating": [5.0, 3.0],
        "Returned": ["No", "Yes"],
    })
    kpis = compute_kpis(sample)
    assert kpis["total_revenue"] == 1500.0
    assert kpis["total_profit"] == 300.0
    assert kpis["profit_margin"] == 20.0
    assert kpis["total_orders"] == 2
    assert kpis["aov"] == 750.0
    assert kpis["return_rate"] == 50.0


def test_hypotheses_and_suspects_and_pdf(tmp_path):
    raw_df = load_raw_data(RAW_DATA_PATH)
    clean_df, log = clean_dataset(raw_df)
    integrity = run_integrity_checks(raw_df)

    hyps = evaluate_hypotheses(clean_df)
    assert len(hyps) == 5
    for h in hyps:
        assert 0.0 <= h["p_value"] <= 1.0

    suspects = evaluate_all_suspects(clean_df, integrity)
    assert len(suspects) == 8

    paradox = check_simpsons_paradox(clean_df)
    assert "paradox_detected" in paradox

    pdf_out = tmp_path / "test_report.pdf"
    generate_pdf_report(
        output_path=pdf_out,
        schema=get_schema_summary(raw_df),
        kpis=compute_kpis(clean_df),
        suspects=suspects,
        hypotheses=hyps,
        cleaning_log=log,
        verdict_summary="Test verdict summary.",
        recommendations=["Test recommendation."],
    )
    assert pdf_out.exists()
    assert pdf_out.stat().st_size > 1000
