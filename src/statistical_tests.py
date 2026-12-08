"""
Statistical Testing & Pattern Discovery Module for NovaMart Data Detective.
Computes formal hypothesis tests (H1-H5), correlation matrices, and
Simpson's paradox checks from the actual dataset.
"""

from typing import Dict, Any, List
import numpy as np
import pandas as pd
from scipy import stats


def _mean_diff_ci(a: pd.Series, b: pd.Series, confidence: float = 0.95) -> tuple:
    """Compute 95% confidence interval for difference in means (mean(a) - mean(b))."""
    a, b = a.dropna(), b.dropna()
    if len(a) < 2 or len(b) < 2:
        return (0.0, 0.0)
    diff = a.mean() - b.mean()
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    df_dof = len(a) + len(b) - 2
    t_crit = stats.t.ppf((1 + confidence) / 2.0, df=df_dof)
    return (round(float(diff - t_crit * se), 4), round(float(diff + t_crit * se), 4))


def evaluate_hypotheses(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Evaluate 5 core business hypotheses dynamically using SciPy statistical tests.
    Never hardcodes p-values or significance.
    """
    results: List[Dict[str, Any]] = []
    if df.empty or "Year" not in df.columns:
        return results

    years = sorted(df["Year"].dropna().unique().tolist())
    early_year = years[0] if len(years) >= 2 else None
    late_year = years[-1] if len(years) >= 2 else None

    # H1: Customer demand (monthly order volume) declined between early_year and late_year
    if early_year and late_year and early_year != late_year:
        monthly_orders = df.groupby(["Year", "Month"], as_index=False)["Order_ID"].nunique()
        g1 = monthly_orders[monthly_orders["Year"] == early_year]["Order_ID"]
        g2 = monthly_orders[monthly_orders["Year"] == late_year]["Order_ID"]
        t_stat, p_val = stats.ttest_ind(g1, g2, equal_var=False)
        ci = _mean_diff_ci(g2, g1)
        sig = p_val < 0.05
        direction = "declined" if g2.mean() < g1.mean() else "increased"
        results.append({
            "id": "H1",
            "title": "Customer Demand Decline",
            "null_hypothesis": f"Mean monthly order volume in {late_year} equals mean monthly order volume in {early_year}.",
            "alt_hypothesis": f"Mean monthly order volume in {late_year} differs significantly from {early_year}.",
            "method": "Welch's Two-Sample t-test (monthly order counts)",
            "sample_size": f"{len(g1)} months ({early_year}) vs {len(g2)} months ({late_year})",
            "test_statistic": f"t = {t_stat:.4f}",
            "p_value": float(p_val),
            "ci_95": f"[{ci[0]:+.2f}, {ci[1]:+.2f}] orders/month",
            "supported": bool(sig and g2.mean() < g1.mean()),
            "interpretation": (
                f"Monthly orders averaged {g1.mean():.1f} in {early_year} vs {g2.mean():.1f} in {late_year} "
                f"({direction}). {'Statistically significant' if sig else 'Not statistically significant'} at alpha=0.05 (p={p_val:.4e})."
            ),
            "limitations": "Monthly aggregation has small sample size (12 months/year); seasonality may affect variance.",
        })

    # H2: Delivery delays are associated with lower customer satisfaction
    if "Delivery_Days" in df.columns and "Customer_Rating" in df.columns:
        sub = df[["Delivery_Days", "Customer_Rating"]].dropna()
        r_val, p_val = stats.pearsonr(sub["Delivery_Days"], sub["Customer_Rating"])
        delayed = sub[sub["Delivery_Days"] > 5]["Customer_Rating"]
        ontime = sub[sub["Delivery_Days"] <= 5]["Customer_Rating"]
        ci = _mean_diff_ci(delayed, ontime)
        sig = p_val < 0.05
        results.append({
            "id": "H2",
            "title": "Delivery Delays & Customer Satisfaction",
            "null_hypothesis": "There is no linear correlation between Delivery_Days and Customer_Rating (r = 0).",
            "alt_hypothesis": "Delivery_Days is negatively correlated with Customer_Rating (r != 0).",
            "method": "Pearson Correlation + 95% CI for Rating Difference (>5 days vs <=5 days)",
            "sample_size": f"n = {len(sub):,} rated orders",
            "test_statistic": f"r = {r_val:.4f}",
            "p_value": float(p_val),
            "ci_95": f"[{ci[0]:+.3f}, {ci[1]:+.3f}] rating points (>5d vs <=5d)",
            "supported": bool(sig and r_val < 0),
            "interpretation": (
                f"Correlation r = {r_val:.4f} (p={p_val:.4e}). Orders taking >5 days average {delayed.mean():.2f} stars "
                f"vs {ontime.mean():.2f} stars for <=5 days."
            ),
            "limitations": "Correlation does not prove causation; product quality or category may confound delivery time.",
        })

    # H3: Increasing returns are reducing business performance (profitability)
    if "Returned" in df.columns and "Profit" in df.columns:
        ret_yes = df[df["Returned"] == "Yes"]["Profit"].dropna()
        ret_no = df[df["Returned"] == "No"]["Profit"].dropna()
        t_stat, p_val = stats.ttest_ind(ret_yes, ret_no, equal_var=False)
        ci = _mean_diff_ci(ret_yes, ret_no)
        sig = p_val < 0.05
        results.append({
            "id": "H3",
            "title": "Product Returns & Profitability",
            "null_hypothesis": "Mean profit of returned orders equals mean profit of non-returned orders.",
            "alt_hypothesis": "Mean profit of returned orders differs significantly from non-returned orders.",
            "method": "Welch's Two-Sample t-test (Profit: Returned vs Non-Returned)",
            "sample_size": f"Returned: {len(ret_yes):,} | Non-Returned: {len(ret_no):,}",
            "test_statistic": f"t = {t_stat:.4f}",
            "p_value": float(p_val),
            "ci_95": f"[{ci[0]:+.2f}, {ci[1]:+.2f}] INR profit/order",
            "supported": bool(sig and ret_yes.mean() < ret_no.mean()),
            "interpretation": (
                f"Returned orders average INR {ret_yes.mean():.2f} profit vs INR {ret_no.mean():.2f} for non-returned "
                f"(p={p_val:.4e})."
            ),
            "limitations": "Recorded Profit may not include reverse-logistics handling costs.",
        })

    # H4: Discounting is reducing profit margins
    if "Discount_Percent" in df.columns and "Profit_Margin" in df.columns:
        sub = df[["Discount_Percent", "Profit_Margin"]].dropna()
        r_val, p_val = stats.pearsonr(sub["Discount_Percent"], sub["Profit_Margin"])
        high_disc = sub[sub["Discount_Percent"] >= 20]["Profit_Margin"]
        low_disc = sub[sub["Discount_Percent"] < 20]["Profit_Margin"]
        ci = _mean_diff_ci(high_disc, low_disc)
        sig = p_val < 0.05
        results.append({
            "id": "H4",
            "title": "Discounting & Profit Margin Erosion",
            "null_hypothesis": "Discount_Percent has no correlation with Profit_Margin (r = 0).",
            "alt_hypothesis": "Higher Discount_Percent is associated with lower Profit_Margin (r != 0).",
            "method": "Pearson Correlation + 95% CI (>=20% vs <20% discount)",
            "sample_size": f"n = {len(sub):,} orders",
            "test_statistic": f"r = {r_val:.4f}",
            "p_value": float(p_val),
            "ci_95": f"[{ci[0]:+.2f}%, {ci[1]:+.2f}%] margin diff",
            "supported": bool(sig and r_val < 0),
            "interpretation": (
                f"Discount_Percent and Profit_Margin show r = {r_val:.4f} (p={p_val:.4e}). "
                f"Orders with >=20% discount average {high_disc.mean():.2f}% margin vs {low_disc.mean():.2f}% for <20%."
            ),
            "limitations": "High discounts may be concentrated in specific categories with different base margins.",
        })

    # H5: Specific product categories have significantly different profit margins
    if "Product_Category" in df.columns and "Profit_Margin" in df.columns:
        groups = [g["Profit_Margin"].dropna().values for _, g in df.groupby("Product_Category") if len(g["Profit_Margin"].dropna()) > 1]
        if len(groups) >= 2:
            f_stat, p_val = stats.f_oneway(*groups)
            sig = p_val < 0.05
            cat_means = df.groupby("Product_Category")["Profit_Margin"].mean().sort_values()
            lowest_cat, highest_cat = cat_means.index[0], cat_means.index[-1]
            results.append({
                "id": "H5",
                "title": "Category-Level Margin Disparity",
                "null_hypothesis": "All Product_Category groups have equal mean Profit_Margin.",
                "alt_hypothesis": "At least one Product_Category has a significantly different mean Profit_Margin.",
                "method": "One-Way ANOVA across Product Categories",
                "sample_size": f"n = {len(df):,} orders across {len(groups)} categories",
                "test_statistic": f"F = {f_stat:.4f}",
                "p_value": float(p_val),
                "ci_95": f"Lowest: {lowest_cat} ({cat_means.iloc[0]:.2f}%) | Highest: {highest_cat} ({cat_means.iloc[-1]:.2f}%)",
                "supported": bool(sig),
                "interpretation": (
                    f"ANOVA F = {f_stat:.2f} (p={p_val:.4e}). {lowest_cat} has the lowest mean margin ({cat_means.iloc[0]:.2f}%), "
                    f"while {highest_cat} has the highest ({cat_means.iloc[-1]:.2f}%)."
                ),
                "limitations": "ANOVA detects overall difference; post-hoc tests are needed for pairwise comparisons.",
            })

    return results


def compute_correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Pearson correlation matrix for key numeric variables."""
    cols = [c for c in ["Quantity", "Unit_Price", "Discount_Percent", "Revenue", "Cost", "Profit", "Profit_Margin", "Delivery_Days", "Customer_Rating"] if c in df.columns]
    if len(cols) < 2:
        return pd.DataFrame()
    return df[cols].corr().round(3)


def check_simpsons_paradox(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Check whether aggregate correlation between Discount_Percent and Profit_Margin
    or Delivery_Days and Customer_Rating reverses within subgroups (Product_Category, Customer_Type, Region).
    Only reports Simpson's paradox if an actual sign reversal is observed.
    """
    findings = []
    pairs = [
        ("Discount_Percent", "Profit_Margin"),
        ("Delivery_Days", "Customer_Rating"),
    ]
    subgroups = ["Product_Category", "Customer_Type", "Region"]

    for x_col, y_col in pairs:
        if x_col not in df.columns or y_col not in df.columns:
            continue
        sub = df[[x_col, y_col]].dropna()
        if len(sub) < 10:
            continue
        overall_r, _ = stats.pearsonr(sub[x_col], sub[y_col])

        for grp in subgroups:
            if grp not in df.columns:
                continue
            grp_corrs = {}
            for name, gdf in df.groupby(grp):
                gsub = gdf[[x_col, y_col]].dropna()
                if len(gsub) >= 30 and gsub[x_col].std() > 0 and gsub[y_col].std() > 0:
                    r, _ = stats.pearsonr(gsub[x_col], gsub[y_col])
                    grp_corrs[str(name)] = round(float(r), 4)
            if grp_corrs:
                # Check if majority or all subgroups have opposite sign to overall_r
                opposite = [k for k, v in grp_corrs.items() if (v * overall_r < 0) and abs(v) > 0.02]
                if len(opposite) >= max(1, len(grp_corrs) // 2) and abs(overall_r) > 0.02:
                    findings.append({
                        "x": x_col,
                        "y": y_col,
                        "overall_r": round(float(overall_r), 4),
                        "subgroup": grp,
                        "subgroup_corrs": grp_corrs,
                        "reversed_groups": opposite,
                    })

    return {
        "paradox_detected": len(findings) > 0,
        "findings": findings,
    }
