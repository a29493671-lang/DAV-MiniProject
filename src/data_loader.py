"""
Data Loader Module for NovaMart Data Detective.
Loads the raw CSV without modifying it, parses dates, and provides
cached access to raw and cleaned datasets plus schema metadata.
"""

from pathlib import Path
from typing import Dict, Any, Tuple
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "NovaMart_Data_Detective_Raw.csv"
PROCESSED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "novamart_cleaned.csv"


def load_raw_data(path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load the raw NovaMart CSV file without altering original values."""
    if not path.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at {path}. Please place NovaMart_Data_Detective_Raw.csv in data/raw/."
        )
    df = pd.read_csv(path, low_memory=False)
    return df


def get_schema_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """Dynamically inspect available columns and basic dataset coverage."""
    cols = list(df.columns)
    date_col = "Order_Date" if "Order_Date" in cols else None
    parsed_dates = pd.to_datetime(df[date_col], errors="coerce") if date_col else pd.Series(dtype="datetime64[ns]")

    return {
        "row_count": len(df),
        "column_count": len(cols),
        "columns": cols,
        "dtypes": {col: str(df[col].dtype) for col in cols},
        "unique_orders": int(df["Order_ID"].nunique()) if "Order_ID" in cols else len(df),
        "unique_customers": int(df["Customer_ID"].nunique()) if "Customer_ID" in cols else 0,
        "regions": sorted(df["Region"].dropna().unique().tolist()) if "Region" in cols else [],
        "categories": sorted(df["Product_Category"].dropna().unique().tolist()) if "Product_Category" in cols else [],
        "customer_types": sorted(df["Customer_Type"].dropna().unique().tolist()) if "Customer_Type" in cols else [],
        "marketing_channels": sorted(df["Marketing_Channel"].dropna().unique().tolist()) if "Marketing_Channel" in cols else [],
        "date_min": parsed_dates.min().strftime("%Y-%m-%d") if not parsed_dates.dropna().empty else "N/A",
        "date_max": parsed_dates.max().strftime("%Y-%m-%d") if not parsed_dates.dropna().empty else "N/A",
    }


@st.cache_data(show_spinner="Loading & inspecting NovaMart dataset...")
def get_datasets() -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Load raw dataset, run cleaning pipeline, save cleaned copy to data/processed/,
    and return (raw_df, clean_df, cleaning_log).
    """
    from src.data_quality import clean_dataset

    raw_df = load_raw_data()
    clean_df, cleaning_log = clean_dataset(raw_df)

    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(PROCESSED_DATA_PATH, index=False)

    return raw_df, clean_df, cleaning_log
