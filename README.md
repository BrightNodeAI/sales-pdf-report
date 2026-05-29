# Sales PDF Report Generator

A Python tool to automatically generate professional, branded PDF reports from raw sales data.
Feed it a CSV or Excel file and it outputs a clean, client-ready PDF with KPI tables and charts.
Built with Python, ReportLab, Matplotlib, and Pandas.

![Python](https://img.shields.io/badge/Python-3.9+-blue?style=flat)
![ReportLab](https://img.shields.io/badge/ReportLab-4.0-orange?style=flat)
![Pandas](https://img.shields.io/badge/Pandas-2.0-green?style=flat)
![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat)

---
## Screenshot

![CSV Cleaner GUI](PDF_Report_Generator_1.png)
![CSV Cleaner GUI](PDF_Report_Generator_2.png)
![CSV Cleaner GUI](PDF_Report_Generator_3.png)


## Screenshot

Add a screenshot of the generated PDF here after running the app.

---

## What It Does

- Reads sales data from CSV or Excel (.csv, .xlsx)
- Calculates KPIs automatically - total revenue, average order value, top products, monthly growth
- Generates bar charts and line graphs embedded in the PDF
- Produces a multi-page, branded PDF report ready to send to clients
- Configurable company name, logo, date range, and colour theme

---

## Install

```bash
git clone https://github.com/BrightNodeAI/sales-pdf-report.git
cd sales-pdf-report
pip install pandas numpy matplotlib reportlab openpyxl
python report_generator.py --input sales_data.csv --output report.pdf
```

---

## Usage

```bash
# Generate report from CSV
python report_generator.py --input sales_data.csv

# Specify output filename
python report_generator.py --input sales_data.xlsx --output Q2_Sales_Report.pdf

# Set company name in header
python report_generator.py --input sales_data.csv --company "BrightNode Analytics"
```

---

## Report Contents

Page 1 - Cover with company name, date range, and generated date

Page 2 - KPI summary table (revenue, orders, avg order value, growth %)

Page 3 - Monthly revenue bar chart

Page 4 - Top 10 products table and pie chart

Page 5 - Regional breakdown (if region column is present)

---

## Project Structure

```
sales-pdf-report/
    report_generator.py     - Main script (CLI entry point)
    kpi_calculator.py       - KPI logic using Pandas
    chart_builder.py        - Matplotlib chart generation
    pdf_builder.py          - ReportLab PDF assembly
    sample_data/
        sample_sales.csv    - Example input file to test with
    requirements.txt
    screenshot.png
    README.md
```

---

## Sample Input Format

Your CSV should include columns like:

```
date, product, category, region, quantity, unit_price, total_revenue
2024-01-05, Product A, Electronics, North, 3, 150.00, 450.00
```

The script auto-detects column names.

---

## Requirements

```
pandas>=1.5.0
numpy>=1.23.0
matplotlib>=3.7.0
reportlab>=4.0.0
openpyxl>=3.1.0
```

---

## Skills Demonstrated

Python, Pandas, ReportLab, Matplotlib, PDF generation, KPI calculation, data automation, argparse, business reporting

---

## Freelance Applications

- Monthly and quarterly business reports for SMBs
- Automated client-facing performance summaries
- E-commerce sales dashboards exported to PDF
- Finance team reporting automation

---

Built by [BrightNode AI](https://www.freelancer.pk/u/BrightNodeAI) - Python Data Science and AI specialists
