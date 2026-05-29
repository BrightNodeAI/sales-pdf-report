"""
chart_builder.py
Generates Matplotlib charts and saves them as temporary PNG files.
"""

import io
import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd


# ── Colour palette ────────────────────────────────────────────────────────────
BAR_COLOR = "#2E86AB"
LINE_COLOR = "#E84855"
PIE_COLORS = [
    "#2E86AB", "#E84855", "#F4A261", "#57CC99", "#8338EC",
    "#FB5607", "#FFBE0B", "#3A86FF", "#06D6A0", "#EF476F",
]


def _save_fig(fig) -> io.BytesIO:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    buf.seek(0)
    plt.close(fig)
    return buf


def monthly_bar_chart(monthly: pd.Series, color: str = BAR_COLOR) -> io.BytesIO:
    """Bar chart of monthly revenue."""
    fig, ax = plt.subplots(figsize=(9, 4))
    labels = [str(p) for p in monthly.index]
    ax.bar(labels, monthly.values, color=color, edgecolor="white", linewidth=0.5)
    ax.set_title("Monthly Revenue", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue ($)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.tick_params(axis="x", rotation=45)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return _save_fig(fig)


def top_products_pie(products_df: pd.DataFrame, color: str = BAR_COLOR) -> io.BytesIO:
    """Pie chart for top products."""
    if products_df.empty:
        return None
    fig, ax = plt.subplots(figsize=(7, 7))
    labels = products_df["product"].tolist()
    values = products_df["total_revenue"].tolist()
    wedges, texts, autotexts = ax.pie(
        values,
        labels=labels,
        autopct="%1.1f%%",
        colors=PIE_COLORS[: len(values)],
        startangle=140,
        pctdistance=0.82,
    )
    for t in autotexts:
        t.set_fontsize(8)
    ax.set_title("Top Products by Revenue", fontsize=14, fontweight="bold", pad=12)
    fig.tight_layout()
    return _save_fig(fig)


def regional_bar_chart(regional_df: pd.DataFrame, color: str = BAR_COLOR) -> io.BytesIO:
    """Horizontal bar chart for regional breakdown."""
    if regional_df is None or regional_df.empty:
        return None
    fig, ax = plt.subplots(figsize=(8, max(3, len(regional_df) * 0.55)))
    ax.barh(
        regional_df["region"],
        regional_df["total_revenue"],
        color=PIE_COLORS[: len(regional_df)],
        edgecolor="white",
    )
    ax.set_title("Revenue by Region", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Revenue ($)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.invert_yaxis()
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return _save_fig(fig)
