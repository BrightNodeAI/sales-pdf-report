"""
report_generator.py
CLI entry point – ties kpi_calculator, chart_builder, and pdf_builder together.

Usage:
    python report_generator.py --input sales_data.csv
    python report_generator.py --input sales_data.xlsx --output Q2_Report.pdf
    python report_generator.py --input sales_data.csv --company "Acme Corp" --color "#E84855"
"""

import argparse
import sys
from pathlib import Path

from kpi_calculator import load_data, calculate_kpis, monthly_revenue, top_products, regional_breakdown
from chart_builder import monthly_bar_chart, top_products_pie, regional_bar_chart
from pdf_builder import build_pdf


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate a branded PDF sales report from CSV or Excel data."
    )
    parser.add_argument(
        "--input", "-i", required=True,
        help="Path to the input CSV or Excel file (.csv / .xlsx)"
    )
    parser.add_argument(
        "--output", "-o", default=None,
        help="Output PDF filename (default: <input_stem>_report.pdf)"
    )
    parser.add_argument(
        "--company", "-c", default="My Company",
        help='Company name shown on the cover page (default: "My Company")'
    )
    parser.add_argument(
        "--color", default="#2E86AB",
        help='Accent hex colour for headings and charts (default: #2E86AB)'
    )
    return parser.parse_args()


def main():
    args = parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"[✗] File not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    output_path = args.output or f"{input_path.stem}_report.pdf"

    print(f"[·] Loading data from {input_path} …")
    df = load_data(str(input_path))
    print(f"    {len(df):,} rows loaded.")

    print("[·] Calculating KPIs …")
    kpis = calculate_kpis(df)
    monthly = monthly_revenue(df)
    products = top_products(df)
    regional = regional_breakdown(df)

    print("[·] Building charts …")
    monthly_buf = monthly_bar_chart(monthly, color=args.color) if not monthly.empty else None
    pie_buf = top_products_pie(products, color=args.color) if not products.empty else None
    regional_buf = regional_bar_chart(regional, color=args.color) if regional is not None else None

    print("[·] Assembling PDF …")
    build_pdf(
        output_path=output_path,
        company=args.company,
        kpis=kpis,
        monthly_series=monthly,
        products_df=products,
        regional_df=regional,
        monthly_chart_buf=monthly_buf,
        pie_chart_buf=pie_buf,
        regional_chart_buf=regional_buf,
        accent=args.color,
    )


if __name__ == "__main__":
    main()
