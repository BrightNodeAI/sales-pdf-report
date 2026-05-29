"""
kpi_calculator.py
Calculates KPIs from sales data using Pandas.
"""

import pandas as pd
import numpy as np


def load_data(filepath: str) -> pd.DataFrame:
    """Load CSV or Excel sales data and normalise column names."""
    if filepath.endswith(".xlsx"):
        df = pd.read_excel(filepath)
    else:
        df = pd.read_csv(filepath)

    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Auto-detect date column
    for col in df.columns:
        if "date" in col:
            df[col] = pd.to_datetime(df[col], errors="coerce")
            df.rename(columns={col: "date"}, inplace=True)
            break

    # Auto-detect revenue column
    for col in df.columns:
        if "revenue" in col or "total" in col or "sales" in col:
            df.rename(columns={col: "total_revenue"}, inplace=True)
            break

    return df


def calculate_kpis(df: pd.DataFrame) -> dict:
    """Return a dict of top-level KPIs."""
    kpis = {}

    # Total revenue
    if "total_revenue" in df.columns:
        kpis["total_revenue"] = df["total_revenue"].sum()
    else:
        kpis["total_revenue"] = 0

    # Total orders
    kpis["total_orders"] = len(df)

    # Average order value
    kpis["avg_order_value"] = (
        kpis["total_revenue"] / kpis["total_orders"] if kpis["total_orders"] else 0
    )

    # Date range
    if "date" in df.columns:
        kpis["date_from"] = df["date"].min()
        kpis["date_to"] = df["date"].max()
    else:
        kpis["date_from"] = kpis["date_to"] = None

    # Monthly growth (last vs second-to-last month)
    kpis["monthly_growth_pct"] = _monthly_growth(df)

    return kpis


def _monthly_growth(df: pd.DataFrame) -> float:
    if "date" not in df.columns or "total_revenue" not in df.columns:
        return 0.0
    df = df.dropna(subset=["date"])
    df["month"] = df["date"].dt.to_period("M")
    monthly = df.groupby("month")["total_revenue"].sum().sort_index()
    if len(monthly) < 2:
        return 0.0
    prev, last = monthly.iloc[-2], monthly.iloc[-1]
    return ((last - prev) / prev * 100) if prev else 0.0


def monthly_revenue(df: pd.DataFrame) -> pd.Series:
    """Return monthly revenue as a Pandas Series."""
    if "date" not in df.columns or "total_revenue" not in df.columns:
        return pd.Series(dtype=float)
    df = df.dropna(subset=["date"]).copy()
    df["month"] = df["date"].dt.to_period("M")
    return df.groupby("month")["total_revenue"].sum().sort_index()


def top_products(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Return top-N products by total revenue."""
    col = next((c for c in df.columns if "product" in c), None)
    if col is None or "total_revenue" not in df.columns:
        return pd.DataFrame()
    return (
        df.groupby(col)["total_revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
        .reset_index()
        .rename(columns={col: "product"})
    )


def regional_breakdown(df: pd.DataFrame) -> pd.DataFrame | None:
    """Return revenue by region, or None if no region column exists."""
    col = next((c for c in df.columns if "region" in c), None)
    if col is None or "total_revenue" not in df.columns:
        return None
    return (
        df.groupby(col)["total_revenue"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
        .rename(columns={col: "region"})
    )
