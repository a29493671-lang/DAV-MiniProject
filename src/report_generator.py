"""
PDF & Markdown Report Generator for NovaMart Data Detective.
Generates a 15-section executive investigation report using fpdf2.
"""

from pathlib import Path
from typing import Dict, Any, List
import pandas as pd
from fpdf import FPDF


def _safe_text(text: str) -> str:
    """Replace characters unsupported by standard latin-1 PDF fonts."""
    return (
        str(text)
        .replace("\u20b9", "INR ")
        .replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .encode("latin-1", "replace")
        .decode("latin-1")
    )


class InvestigationPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, "CASE FILE #047 | NOVAMART DATA DETECTIVE INVESTIGATION", align="R", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 10, f"Page {self.page_no()} | Synthetic Dataset Disclosure: NovaMart data is synthetic.", align="C")


def generate_pdf_report(
    output_path: Path,
    schema: Dict[str, Any],
    kpis: Dict[str, Any],
    suspects: List[Dict[str, Any]],
    hypotheses: List[Dict[str, Any]],
    cleaning_log: Dict[str, Any],
    verdict_summary: str,
    recommendations: List[str],
) -> Path:
    """Generate a structured 15-section PDF investigation report."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    pdf = InvestigationPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    def add_section(title: str, body: str):
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 8, _safe_text(title), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(0, 5.5, _safe_text(body))
        pdf.ln(3)

    # Title
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 10, "DATA DETECTIVE: THE CASE OF THE DISAPPEARING PERFORMANCE", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(0, 6, "Forensic Business Analytics Investigation Report - NovaMart E-Commerce", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    add_section("1. Project Introduction",
        "This report documents a forensic data analytics investigation into NovaMart, a fictional Indian e-commerce company "
        "experiencing a reported decline in business performance. Rather than relying on surface-level dashboards, "
        "this investigation systematically tests competing hypotheses using statistical inference and anomaly detection.")

    add_section("2. Problem Statement",
        "Management's initial assumption was: 'Customers have stopped buying products.' "
        "Our objective is to test this assumption against transaction evidence and identify the true drivers of performance change.")

    add_section("3. Domain",
        "E-Commerce & Business Analytics (Indian Retail Market).")

    add_section("4. Dataset Source & Description",
        f"DISCLOSURE: NovaMart and its transaction dataset are 100% synthetic, designed for academic analytics. "
        f"The raw dataset contains {schema.get('row_count', 0):,} rows and {schema.get('column_count', 0)} columns, "
        f"covering {schema.get('date_min')} to {schema.get('date_max')} across {len(schema.get('regions', []))} regions "
        f"and {schema.get('unique_customers', 0):,} unique customers.")

    add_section("5. Methodology",
        "We applied a 5-stage forensic pipeline: (1) Raw data preservation & 10-point integrity audit, "
        "(2) Reproducible KPI & time-series decomposition, (3) 8-suspect evaluation, "
        "(4) IQR/Z-score anomaly detection & Simpson's paradox screening, and (5) Formal hypothesis testing (Welch's t-test, Pearson r, ANOVA).")

    steps_txt = "\n".join([f"- {s}" for s in cleaning_log.get("steps", [])])
    add_section("6. Data Cleaning",
        f"Raw rows: {cleaning_log.get('raw_rows', 0):,} -> Cleaned rows: {cleaning_log.get('cleaned_rows', 0):,}.\n{steps_txt}")

    add_section("7. Exploratory Data Analysis (Core KPIs)",
        f"Total Revenue: INR {kpis.get('total_revenue', 0):,.2f} | Total Profit: INR {kpis.get('total_profit', 0):,.2f} "
        f"(Margin: {kpis.get('profit_margin', 0):.2f}%)\n"
        f"Total Orders: {kpis.get('total_orders', 0):,} | AOV: INR {kpis.get('aov', 0):,.2f}\n"
        f"Avg Delivery: {kpis.get('avg_delivery_days', 0):.2f} days | Avg Rating: {kpis.get('avg_rating', 0):.2f}/5.0 | Return Rate: {kpis.get('return_rate', 0):.2f}%")

    add_section("8. Visual Findings",
        "Interactive Plotly visualizations in the Evidence Room and Investigation Timeline track monthly revenue, profit, "
        "order volume, regional performance, category margins, return rates, and delivery times across 2024-2026.")

    add_section("9. Anomaly Detection",
        "IQR and Z-score (>3) methods were applied to Revenue, Profit, Quantity, Unit_Price, and Delivery_Days. "
        "High-value Corporate/bulk orders were flagged as statistical outliers but preserved as legitimate transactions.")

    hyp_txt = "\n".join([
        f"- {h['id']} ({h['title']}): {h['test_statistic']}, p={h['p_value']:.4e} -> {'SUPPORTED' if h['supported'] else 'NOT SUPPORTED'}. {h['interpretation']}"
        for h in hypotheses
    ])
    add_section("10. Hypothesis Testing", hyp_txt if hyp_txt else "No hypotheses evaluated.")

    susp_txt = "\n".join([
        f"- {s['id']} - {s['name']} [{s['status']} | {s['evidence_strength']}]: {s['finding']}"
        for s in suspects
    ])
    add_section("11. Investigation Results (8 Suspects)", susp_txt)

    add_section("12. Final Verdict", verdict_summary)

    rec_txt = "\n".join([f"- {r}" for r in recommendations])
    add_section("13. Business Recommendations", rec_txt)

    add_section("14. Limitations",
        "1. Synthetic dataset: patterns reflect simulated dynamics rather than live ERP logs.\n"
        "2. Observational data: statistical correlations (e.g., delivery time vs rating) do not prove causation.\n"
        "3. Missing values: 750 rows lacked Customer_Rating, Age_Group, and Marketing_Channel.")

    add_section("15. Conclusion",
        "By combining forensic data auditing with formal statistical testing, this investigation moves beyond "
        "surface-level assumptions to provide an evidence-backed diagnosis of NovaMart's performance.")

    pdf.output(str(output_path))
    return output_path
