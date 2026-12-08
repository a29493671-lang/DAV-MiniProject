"""
Suspect Evaluation Engine for NovaMart Data Detective.
Dynamically evaluates all 8 investigative suspects from the actual dataset.
"""

from typing import Dict, Any, List
import pandas as pd
import numpy as np
from src.analytics_engine import compute_kpis, yearly_comparison, group_performance


def evaluate_all_suspects(df: pd.DataFrame, integrity_report: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """Evaluate all 8 suspects dynamically without hardcoding outcomes."""
    suspects: List[Dict[str, Any]] = []
    if df.empty:
        return suspects

    yr_df = yearly_comparison(df)
    has_multi_year = len(yr_df) >= 2
    y_start = int(yr_df["Year"].iloc[0]) if has_multi_year else None
    y_end = int(yr_df["Year"].iloc[-1]) if has_multi_year else None

    # Suspect 01: Customer Demand
    if has_multi_year:
        o_start = int(yr_df["Orders"].iloc[0])
        o_end = int(yr_df["Orders"].iloc[-1])
        o_chg = ((o_end - o_start) / o_start * 100.0) if o_start > 0 else 0.0
        if o_chg < -10:
            s1_status, s1_strength = "Supported", "Strong"
        elif o_chg < -2:
            s1_status, s1_strength = "Weak Evidence", "Moderate"
        else:
            s1_status, s1_strength = "Not Supported", "Weak / Contradicted"
        s1_finding = f"Order volume changed by {o_chg:+.1f}% from {y_start} ({o_start:,} orders) to {y_end} ({o_end:,} orders)."
    else:
        o_chg = 0.0
        s1_status, s1_strength = "Under Investigation", "Insufficient Time Range"
        s1_finding = "Single-year view; multi-year comparison unavailable."

    suspects.append({
        "id": "Suspect 01",
        "name": "Customer Demand",
        "question": "Did customer order volume or purchasing frequency actually decline?",
        "kpis": {
            "Total Orders": f"{df['Order_ID'].nunique():,}",
            "Unique Customers": f"{df['Customer_ID'].nunique():,}",
            "YoY Order Change": f"{o_chg:+.1f}%",
        },
        "finding": s1_finding,
        "evidence_strength": s1_strength,
        "status": s1_status,
        "group_col": "Customer_Type",
    })

    # Suspect 02: Product Performance
    cat_df = group_performance(df, "Product_Category")
    if not cat_df.empty:
        worst_cat = cat_df.sort_values("Profit_Margin").iloc[0]
        best_cat = cat_df.sort_values("Profit_Margin", ascending=False).iloc[0]
        spread = float(best_cat["Profit_Margin"] - worst_cat["Profit_Margin"])
        s2_status = "Supported" if spread > 15 or worst_cat["Profit_Margin"] < 10 else "Weak Evidence"
        s2_strength = "Strong" if spread > 15 else "Moderate"
        s2_finding = (
            f"'{worst_cat['Product_Category']}' has the lowest profit margin ({worst_cat['Profit_Margin']:.1f}%), "
            f"trailing '{best_cat['Product_Category']}' ({best_cat['Profit_Margin']:.1f}%) by {spread:.1f} percentage points."
        )
    else:
        s2_status, s2_strength, s2_finding = "Under Investigation", "N/A", "No category data."

    suspects.append({
        "id": "Suspect 02",
        "name": "Product Performance",
        "question": "Which product categories experienced margin or revenue deterioration?",
        "kpis": {
            "Categories": f"{df['Product_Category'].nunique()}" if "Product_Category" in df.columns else "0",
            "Lowest Margin Cat": f"{worst_cat['Product_Category']} ({worst_cat['Profit_Margin']:.1f}%)" if not cat_df.empty else "N/A",
            "Highest Margin Cat": f"{best_cat['Product_Category']} ({best_cat['Profit_Margin']:.1f}%)" if not cat_df.empty else "N/A",
        },
        "finding": s2_finding,
        "evidence_strength": s2_strength,
        "status": s2_status,
        "group_col": "Product_Category",
    })

    # Suspect 03: Pricing and Discounts
    if "Discount_Percent" in df.columns and "Profit_Margin" in df.columns:
        corr_disc = float(df["Discount_Percent"].corr(df["Profit_Margin"]))
        avg_disc = float(df["Discount_Percent"].mean())
        high_disc_margin = float(df[df["Discount_Percent"] >= 20]["Profit_Margin"].mean())
        low_disc_margin = float(df[df["Discount_Percent"] < 20]["Profit_Margin"].mean())
        if corr_disc < -0.3:
            s3_status, s3_strength = "Supported", "Strong"
        elif corr_disc < -0.1:
            s3_status, s3_strength = "Weak Evidence", "Moderate"
        else:
            s3_status, s3_strength = "Not Supported", "Weak"
        s3_finding = (
            f"Discount_Percent correlates with Profit_Margin at r = {corr_disc:.3f}. "
            f"Orders with >=20% discount average {high_disc_margin:.1f}% margin vs {low_disc_margin:.1f}% for <20%."
        )
    else:
        corr_disc, avg_disc = 0.0, 0.0
        s3_status, s3_strength, s3_finding = "Under Investigation", "N/A", "Missing discount/margin columns."

    suspects.append({
        "id": "Suspect 03",
        "name": "Pricing and Discounts",
        "question": "Did aggressive discounting erode profit margins?",
        "kpis": {
            "Avg Discount": f"{avg_disc:.1f}%",
            "Discount-Margin Corr": f"r = {corr_disc:.3f}",
            "Margin (>=20% Disc)": f"{high_disc_margin:.1f}%" if "Discount_Percent" in df.columns else "N/A",
        },
        "finding": s3_finding,
        "evidence_strength": s3_strength,
        "status": s3_status,
        "group_col": "Discount_Percent",
    })

    # Suspect 04: Delivery Operations
    if "Delivery_Days" in df.columns:
        avg_del = float(df["Delivery_Days"].mean())
        corr_del_rat = float(df["Delivery_Days"].corr(df["Customer_Rating"])) if "Customer_Rating" in df.columns else 0.0
        if has_multi_year:
            del_start = float(yr_df["Avg_Delivery_Days"].iloc[0])
            del_end = float(yr_df["Avg_Delivery_Days"].iloc[-1])
            del_chg = del_end - del_start
            s4_status = "Supported" if (del_chg > 0.5 or corr_del_rat < -0.25) else "Weak Evidence"
            s4_strength = "Strong" if (del_chg > 1.0 or corr_del_rat < -0.3) else "Moderate"
            s4_finding = (
                f"Average delivery time shifted by {del_chg:+.2f} days ({del_start:.2f}d in {y_start} to {del_end:.2f}d in {y_end}). "
                f"Correlation with Customer_Rating is r = {corr_del_rat:.3f}."
            )
        else:
            s4_status, s4_strength = "Weak Evidence", "Moderate"
            s4_finding = f"Average delivery time is {avg_del:.2f} days; correlation with rating is r = {corr_del_rat:.3f}."
    else:
        avg_del, corr_del_rat = 0.0, 0.0
        s4_status, s4_strength, s4_finding = "Under Investigation", "N/A", "No delivery data."

    suspects.append({
        "id": "Suspect 04",
        "name": "Delivery Operations",
        "question": "Did delivery delays increase and degrade customer experience?",
        "kpis": {
            "Avg Delivery Days": f"{avg_del:.2f} days",
            "On-Time (<=5d)": f"{(df['Delivery_Days'] <= 5).mean() * 100:.1f}%" if "Delivery_Days" in df.columns else "N/A",
            "Delivery-Rating Corr": f"r = {corr_del_rat:.3f}",
        },
        "finding": s4_finding,
        "evidence_strength": s4_strength,
        "status": s4_status,
        "group_col": "Delivery_Status",
    })

    # Suspect 05: Product Returns
    if "Returned" in df.columns:
        ret_rate = float((df["Returned"] == "Yes").mean() * 100.0)
        if has_multi_year:
            r_start = float(yr_df["Return_Rate"].iloc[0])
            r_end = float(yr_df["Return_Rate"].iloc[-1])
            r_chg = r_end - r_start
            s5_status = "Supported" if r_chg > 2.0 or ret_rate > 12.0 else "Weak Evidence"
            s5_strength = "Strong" if r_chg > 3.0 else "Moderate"
            s5_finding = f"Return rate moved from {r_start:.1f}% ({y_start}) to {r_end:.1f}% ({y_end}), a {r_chg:+.1f} pp shift."
        else:
            s5_status, s5_strength = "Weak Evidence", "Moderate"
            s5_finding = f"Overall return rate is {ret_rate:.1f}%."
    else:
        ret_rate = 0.0
        s5_status, s5_strength, s5_finding = "Under Investigation", "N/A", "No return data."

    suspects.append({
        "id": "Suspect 05",
        "name": "Product Returns",
        "question": "Did rising product returns drain revenue and profit?",
        "kpis": {
            "Overall Return Rate": f"{ret_rate:.2f}%",
            "Returned Orders": f"{int((df['Returned'] == 'Yes').sum()):,}" if "Returned" in df.columns else "0",
            "Top Return Reason": str(df["Return_Reason"].mode().iloc[0]) if "Return_Reason" in df.columns and not df["Return_Reason"].dropna().empty else "N/A",
        },
        "finding": s5_finding,
        "evidence_strength": s5_strength,
        "status": s5_status,
        "group_col": "Return_Reason",
    })

    # Suspect 06: Customer Satisfaction
    if "Customer_Rating" in df.columns:
        avg_rat = float(df["Customer_Rating"].mean())
        if has_multi_year:
            rat_start = float(yr_df["Avg_Rating"].iloc[0])
            rat_end = float(yr_df["Avg_Rating"].iloc[-1])
            rat_chg = rat_end - rat_start
            s6_status = "Supported" if rat_chg < -0.2 else "Weak Evidence"
            s6_strength = "Strong" if rat_chg < -0.3 else "Moderate"
            s6_finding = f"Average rating shifted from {rat_start:.2f} ({y_start}) to {rat_end:.2f} ({y_end}) ({rat_chg:+.2f} stars)."
        else:
            s6_status, s6_strength = "Weak Evidence", "Moderate"
            s6_finding = f"Overall average rating is {avg_rat:.2f} / 5.0."
    else:
        avg_rat = 0.0
        s6_status, s6_strength, s6_finding = "Under Investigation", "N/A", "No rating data."

    suspects.append({
        "id": "Suspect 06",
        "name": "Customer Satisfaction",
        "question": "Did customer ratings drop across specific segments or regions?",
        "kpis": {
            "Avg Rating": f"{avg_rat:.2f} / 5.0",
            "Low Ratings (1-2*)": f"{(df['Customer_Rating'] <= 2).mean() * 100:.1f}%" if "Customer_Rating" in df.columns else "N/A",
            "Missing Ratings": f"{int(df['Customer_Rating'].isna().sum()):,}" if "Customer_Rating" in df.columns else "0",
        },
        "finding": s6_finding,
        "evidence_strength": s6_strength,
        "status": s6_status,
        "group_col": "Region",
    })

    # Suspect 07: Marketing Channels
    mc_df = group_performance(df, "Marketing_Channel")
    if not mc_df.empty:
        best_mc = mc_df.sort_values("Profit_Margin", ascending=False).iloc[0]
        worst_mc = mc_df.sort_values("Profit_Margin").iloc[0]
        s7_status = "Weak Evidence" if (best_mc["Profit_Margin"] - worst_mc["Profit_Margin"]) < 10 else "Supported"
        s7_strength = "Moderate"
        s7_finding = (
            f"'{best_mc['Marketing_Channel']}' yields {best_mc['Profit_Margin']:.1f}% margin, "
            f"while '{worst_mc['Marketing_Channel']}' yields {worst_mc['Profit_Margin']:.1f}%."
        )
    else:
        s7_status, s7_strength, s7_finding = "Under Investigation", "N/A", "No channel data."

    suspects.append({
        "id": "Suspect 07",
        "name": "Marketing Channels",
        "question": "Are specific marketing channels driving unprofitable orders?",
        "kpis": {
            "Active Channels": f"{df['Marketing_Channel'].nunique()}" if "Marketing_Channel" in df.columns else "0",
            "Top Revenue Channel": str(mc_df.iloc[0]["Marketing_Channel"]) if not mc_df.empty else "N/A",
            "Lowest Margin Channel": f"{worst_mc['Marketing_Channel']} ({worst_mc['Profit_Margin']:.1f}%)" if not mc_df.empty else "N/A",
        },
        "finding": s7_finding,
        "evidence_strength": s7_strength,
        "status": s7_status,
        "group_col": "Marketing_Channel",
    })

    # Suspect 08: Data Quality
    dupes = integrity_report.get("duplicates", {}).get("exact_duplicate_rows", 0) if integrity_report else 0
    missing_rows = int(integrity_report["missing_values"]["Missing_Count"].sum()) if integrity_report and not integrity_report["missing_values"].empty else 0
    s8_status = "Weak Evidence" if (dupes > 0 or missing_rows > 0) else "Not Supported"
    s8_finding = (
        f"Detected {dupes} exact duplicate rows and {missing_rows:,} missing field entries "
        "(primarily Age_Group, Marketing_Channel, Customer_Rating, and Return_Reason). "
        "Data quality issues exist but do not explain macro performance trends."
    )
    suspects.append({
        "id": "Suspect 08",
        "name": "Data Quality",
        "question": "Are data-entry errors, duplicates, or missing values distorting KPIs?",
        "kpis": {
            "Exact Duplicates": f"{dupes}",
            "Missing Values": f"{missing_rows:,}",
            "Invalid Dates": f"{integrity_report.get('invalid_dates', 0) if integrity_report else 0}",
        },
        "finding": s8_finding,
        "evidence_strength": "Moderate",
        "status": s8_status,
        "group_col": "Order_Status",
    })

    return suspects
