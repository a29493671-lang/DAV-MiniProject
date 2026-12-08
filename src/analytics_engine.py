"""
Analytics Engine for NovaMart Data Detective.
Provides reproducible KPI calculations (with documented formulas and denominators),
time-series aggregations, and segment/regional/product breakdowns.
"""

from typing import Dict, Any, Optional
import pandas as pd
import numpy as np


def compute_kpis(df: pd.DataFrame, delivery_target_days: int = 5) -> Dict[str, Any]:
    """
    Compute core business performance indicators from the given DataFrame.
    Formulas:
      - Total Revenue = sum(Revenue)
      - Total Profit = sum(Profit)
      - Profit Margin (%) = (Total Profit / Total Revenue) * 100  [when Total Revenue != 0]
      - Total Orders = nunique(Order_ID)
      - Average Order Value (AOV) = Total Revenue / Total Orders
      - Average Delivery Time = mean(Delivery_Days)
      - Delivery Performance (%) = (Orders with Delivery_Days <= target) / Eligible Orders * 100
      - Average Customer Rating = mean(Customer_Rating) [ignoring NaN]
      - Return Rate (%) = (Orders with Returned == 'Yes') / Total Orders * 100
    """
    if df.empty:
        return {
            "total_revenue": 0.0,
            "total_profit": 0.0,
            "profit_margin": 0.0,
            "total_orders": 0,
            "unique_customers": 0,
            "total_quantity": 0,
            "aov": 0.0,
            "avg_delivery_days": 0.0,
            "delivery_on_time_pct": 0.0,
            "avg_rating": 0.0,
            "return_rate": 0.0,
        }

    total_revenue = float(df["Revenue"].sum()) if "Revenue" in df.columns else 0.0
    total_profit = float(df["Profit"].sum()) if "Profit" in df.columns else 0.0
    profit_margin = (total_profit / total_revenue * 100.0) if total_revenue != 0 else 0.0

    total_orders = int(df["Order_ID"].nunique()) if "Order_ID" in df.columns else len(df)
    unique_customers = int(df["Customer_ID"].nunique()) if "Customer_ID" in df.columns else 0
    total_quantity = int(df["Quantity"].sum()) if "Quantity" in df.columns else 0

    aov = (total_revenue / total_orders) if total_orders > 0 else 0.0
    avg_delivery_days = float(df["Delivery_Days"].mean()) if "Delivery_Days" in df.columns else 0.0

    if "Delivery_Days" in df.columns:
        eligible_del = df["Delivery_Days"].dropna()
        on_time = (eligible_del <= delivery_target_days).sum()
        delivery_on_time_pct = float(on_time / len(eligible_del) * 100.0) if len(eligible_del) > 0 else 0.0
    else:
        delivery_on_time_pct = 0.0

    avg_rating = float(df["Customer_Rating"].mean()) if "Customer_Rating" in df.columns and not df["Customer_Rating"].dropna().empty else 0.0

    if "Returned" in df.columns:
        returned_orders = int((df["Returned"] == "Yes").sum())
        return_rate = (returned_orders / len(df) * 100.0) if len(df) > 0 else 0.0
    else:
        return_rate = 0.0

    return {
        "total_revenue": round(total_revenue, 2),
        "total_profit": round(total_profit, 2),
        "profit_margin": round(profit_margin, 2),
        "total_orders": total_orders,
        "unique_customers": unique_customers,
        "total_quantity": total_quantity,
        "aov": round(aov, 2),
        "avg_delivery_days": round(avg_delivery_days, 2),
        "delivery_on_time_pct": round(delivery_on_time_pct, 2),
        "avg_rating": round(avg_rating, 2),
        "return_rate": round(return_rate, 2),
    }


def monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate key metrics by YearMonth chronologically."""
    if df.empty or "YearMonth" not in df.columns:
        return pd.DataFrame()

    agg = df.groupby("YearMonth", as_index=False).agg(
        Revenue=("Revenue", "sum"),
        Profit=("Profit", "sum"),
        Orders=("Order_ID", "nunique"),
        Customers=("Customer_ID", "nunique"),
        Quantity=("Quantity", "sum"),
        Avg_Delivery_Days=("Delivery_Days", "mean"),
        Avg_Rating=("Customer_Rating", "mean"),
        Avg_Discount=("Discount_Percent", "mean"),
        Returned_Count=("Returned", lambda s: (s == "Yes").sum()),
        Total_Rows=("Order_ID", "count"),
    )
    agg["Profit_Margin"] = np.where(agg["Revenue"] != 0, agg["Profit"] / agg["Revenue"] * 100.0, 0.0)
    agg["Return_Rate"] = np.where(agg["Total_Rows"] > 0, agg["Returned_Count"] / agg["Total_Rows"] * 100.0, 0.0)
    agg["AOV"] = np.where(agg["Orders"] > 0, agg["Revenue"] / agg["Orders"], 0.0)
    return agg.sort_values("YearMonth").reset_index(drop=True)


def group_performance(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Compute Revenue, Profit, Profit Margin, Orders, Return Rate, and Avg Rating by a categorical column."""
    if df.empty or group_col not in df.columns:
        return pd.DataFrame()

    agg = df.groupby(group_col, as_index=False).agg(
        Revenue=("Revenue", "sum"),
        Profit=("Profit", "sum"),
        Orders=("Order_ID", "nunique"),
        Avg_Delivery_Days=("Delivery_Days", "mean"),
        Avg_Rating=("Customer_Rating", "mean"),
        Avg_Discount=("Discount_Percent", "mean"),
        Returned_Count=("Returned", lambda s: (s == "Yes").sum()),
        Total_Rows=("Order_ID", "count"),
    )
    agg["Profit_Margin"] = np.where(agg["Revenue"] != 0, agg["Profit"] / agg["Revenue"] * 100.0, 0.0)
    agg["Return_Rate"] = np.where(agg["Total_Rows"] > 0, agg["Returned_Count"] / agg["Total_Rows"] * 100.0, 0.0)
    agg["AOV"] = np.where(agg["Orders"] > 0, agg["Revenue"] / agg["Orders"], 0.0)
    return agg.sort_values("Revenue", ascending=False).reset_index(drop=True)


def yearly_comparison(df: pd.DataFrame) -> pd.DataFrame:
    """Compare annual performance across available years (e.g. 2024, 2025, 2026)."""
    if df.empty or "Year" not in df.columns:
        return pd.DataFrame()
    return group_performance(df, "Year").sort_values("Year").reset_index(drop=True)
