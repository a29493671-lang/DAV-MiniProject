"""
Data Quality & Anomaly Detection Module for NovaMart Data Detective.
Implements 10 dataset integrity checks, statistical outlier detection (IQR & Z-score),
and transparent, documented data cleaning.
"""

from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd


def run_integrity_checks(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Execute all 10 dataset integrity checks on the raw DataFrame:
    1. Missing-value detection
    2. Duplicate-record detection
    3. Incorrect data-type detection
    4. Invalid date detection
    5. Negative or impossible values
    6. Revenue calculation validation
    7. Profit calculation validation
    8. Outlier detection (IQR & Z-score)
    9. Categorical inconsistency detection
    10. Logical relationship validation
    """
    report: Dict[str, Any] = {}

    # 1. Missing values
    missing_counts = df.isnull().sum()
    missing_pct = (missing_counts / len(df) * 100).round(2)
    missing_df = pd.DataFrame({
        "Column": missing_counts.index,
        "Missing_Count": missing_counts.values,
        "Missing_Percent": missing_pct.values,
    })
    report["missing_values"] = missing_df[missing_df["Missing_Count"] > 0].reset_index(drop=True)

    # 2. Duplicate records
    exact_dupes = int(df.duplicated().sum())
    order_id_dupes = int(df["Order_ID"].duplicated().sum()) if "Order_ID" in df.columns else 0
    report["duplicates"] = {
        "exact_duplicate_rows": exact_dupes,
        "duplicate_order_ids": order_id_dupes,
        "duplicate_sample": df[df.duplicated(keep=False)].head(20) if exact_dupes > 0 else pd.DataFrame(),
    }

    # 3. Data type checks
    expected_numeric = ["Quantity", "Unit_Price", "Discount_Percent", "Revenue", "Cost", "Profit", "Profit_Margin", "Delivery_Days", "Customer_Rating"]
    dtype_issues = []
    for col in expected_numeric:
        if col in df.columns and not pd.api.types.is_numeric_dtype(df[col]):
            dtype_issues.append({"Column": col, "Actual_Dtype": str(df[col].dtype), "Expected": "numeric"})
    report["dtype_issues"] = dtype_issues

    # 4. Invalid date detection
    if "Order_Date" in df.columns:
        parsed_dates = pd.to_datetime(df["Order_Date"], errors="coerce")
        invalid_dates = int(parsed_dates.isna().sum())
    else:
        invalid_dates = 0
    report["invalid_dates"] = invalid_dates

    # 5. Negative or impossible values
    impossible = {}
    if "Quantity" in df.columns:
        impossible["Quantity <= 0"] = int((df["Quantity"] <= 0).sum())
    if "Unit_Price" in df.columns:
        impossible["Unit_Price <= 0"] = int((df["Unit_Price"] <= 0).sum())
    if "Discount_Percent" in df.columns:
        impossible["Discount_Percent < 0 or > 100"] = int(((df["Discount_Percent"] < 0) | (df["Discount_Percent"] > 100)).sum())
    if "Delivery_Days" in df.columns:
        impossible["Delivery_Days < 0"] = int((df["Delivery_Days"] < 0).sum())
    if "Customer_Rating" in df.columns:
        impossible["Customer_Rating < 1 or > 5"] = int(((df["Customer_Rating"] < 1) | (df["Customer_Rating"] > 5)).sum())
    if "Revenue" in df.columns:
        impossible["Revenue < 0"] = int((df["Revenue"] < 0).sum())
    report["impossible_values"] = impossible

    # 6. Revenue calculation validation
    rev_mismatches = 0
    if all(c in df.columns for c in ["Quantity", "Unit_Price", "Discount_Percent", "Revenue"]):
        expected_rev = (df["Quantity"] * df["Unit_Price"] * (1 - df["Discount_Percent"] / 100.0)).round(2)
        rev_mismatches = int(((df["Revenue"] - expected_rev).abs() > 0.05).sum())
    report["revenue_mismatches"] = rev_mismatches

    # 7. Profit calculation validation
    profit_mismatches = 0
    if all(c in df.columns for c in ["Revenue", "Cost", "Profit"]):
        expected_profit = (df["Revenue"] - df["Cost"]).round(2)
        profit_mismatches = int(((df["Profit"] - expected_profit).abs() > 0.05).sum())
    report["profit_mismatches"] = profit_mismatches

    # 8. Outlier detection (IQR & Z-score)
    outlier_summary = []
    for col in ["Revenue", "Profit", "Quantity", "Unit_Price", "Delivery_Days"]:
        if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
            series = df[col].dropna()
            q1, q3 = series.quantile(0.25), series.quantile(0.75)
            iqr = q3 - q1
            lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
            iqr_outliers = int(((series < lower) | (series > upper)).sum())
            z_scores = (series - series.mean()) / series.std(ddof=0) if series.std(ddof=0) > 0 else pd.Series(0, index=series.index)
            z_outliers = int((z_scores.abs() > 3).sum())
            outlier_summary.append({
                "Column": col,
                "Median": round(float(series.median()), 2),
                "Mean": round(float(series.mean()), 2),
                "IQR_Lower": round(float(lower), 2),
                "IQR_Upper": round(float(upper), 2),
                "IQR_Outliers": iqr_outliers,
                "Z_Score_Outliers_gt3": z_outliers,
            })
    report["outliers"] = pd.DataFrame(outlier_summary)

    # 9. Categorical inconsistency detection (e.g., City whitespace/casing)
    cat_issues = {}
    for col in ["City", "State", "Region", "Product_Category", "Customer_Type", "Marketing_Channel"]:
        if col in df.columns:
            vals = df[col].dropna().astype(str)
            stripped_lower = vals.str.strip().str.lower()
            if vals.nunique() != stripped_lower.nunique():
                cat_issues[col] = f"{vals.nunique()} raw vs {stripped_lower.nunique()} normalized"
    report["categorical_inconsistencies"] = cat_issues

    # 10. Logical relationship validation
    logic_issues = {}
    if "Returned" in df.columns and "Order_Status" in df.columns:
        ret_yes_not_returned = int(((df["Returned"] == "Yes") & (df["Order_Status"] != "Returned")).sum())
        logic_issues["Returned='Yes' but Order_Status!='Returned'"] = ret_yes_not_returned
    if "Returned" in df.columns and "Return_Reason" in df.columns:
        ret_yes_no_reason = int(((df["Returned"] == "Yes") & (df["Return_Reason"].isna())).sum())
        logic_issues["Returned='Yes' but Return_Reason is missing"] = ret_yes_no_reason
    report["logical_issues"] = logic_issues

    return report


def clean_dataset(raw_df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Create a cleaned copy of the raw dataset while preserving raw_df untouched.
    Documents every cleaning decision in cleaning_log.
    """
    df = raw_df.copy()
    log: Dict[str, Any] = {"raw_rows": len(raw_df), "steps": []}

    # 1. Parse Order_Date and add Year, Month, YearMonth helper columns
    if "Order_Date" in df.columns:
        df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
        df["Year"] = df["Order_Date"].dt.year
        df["Month"] = df["Order_Date"].dt.month
        df["YearMonth"] = df["Order_Date"].dt.to_period("M").astype(str)
        log["steps"].append("Parsed Order_Date to datetime and derived Year, Month, YearMonth.")

    # 2. Remove exact duplicate rows
    exact_dupes = int(df.duplicated().sum())
    if exact_dupes > 0:
        df = df.drop_duplicates().reset_index(drop=True)
        log["steps"].append(f"Removed {exact_dupes} exact duplicate rows.")
    else:
        log["steps"].append("No exact duplicate rows found.")

    # 3. Standardize string whitespace in categorical columns
    for col in ["City", "State", "Region", "Product_Category", "Product", "Customer_Type", "Marketing_Channel"]:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    # 4. Flag statistical outliers without deleting legitimate high-value orders
    if "Revenue" in df.columns:
        q1, q3 = df["Revenue"].quantile(0.25), df["Revenue"].quantile(0.75)
        iqr = q3 - q1
        df["Is_Revenue_Outlier"] = df["Revenue"] > (q3 + 1.5 * iqr)
        log["steps"].append(
            f"Flagged {int(df['Is_Revenue_Outlier'].sum())} high-value Revenue records (IQR rule) "
            "without deleting them, as bulk/Corporate orders are legitimate."
        )

    # 5. Note missing values (keep NaN for numeric ratings so averages are not distorted)
    if "Marketing_Channel" in df.columns:
        missing_mc = int(df["Marketing_Channel"].isna().sum())
        if missing_mc > 0:
            df["Marketing_Channel"] = df["Marketing_Channel"].fillna("Unknown")
            log["steps"].append(f"Filled {missing_mc} missing Marketing_Channel values with 'Unknown'.")

    if "Age_Group" in df.columns:
        missing_ag = int(df["Age_Group"].isna().sum())
        if missing_ag > 0:
            df["Age_Group"] = df["Age_Group"].fillna("Unknown")
            log["steps"].append(f"Filled {missing_ag} missing Age_Group values with 'Unknown'.")

    log["cleaned_rows"] = len(df)
    return df, log
