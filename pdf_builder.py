"""
pdf_builder.py
Assembles the final PDF using ReportLab Platypus.
"""

import io
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable,
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _styles(accent: str = "#2E86AB"):
    base = getSampleStyleSheet()
    accent_color = colors.HexColor(accent)
    return {
        "cover_title": ParagraphStyle(
            "cover_title",
            fontSize=32,
            fontName="Helvetica-Bold",
            textColor=accent_color,
            alignment=TA_CENTER,
            spaceAfter=10,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            fontSize=14,
            fontName="Helvetica",
            textColor=colors.HexColor("#555555"),
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "section_heading": ParagraphStyle(
            "section_heading",
            fontSize=16,
            fontName="Helvetica-Bold",
            textColor=accent_color,
            spaceBefore=14,
            spaceAfter=6,
        ),
        "body": ParagraphStyle(
            "body",
            fontSize=10,
            fontName="Helvetica",
            textColor=colors.HexColor("#333333"),
            spaceAfter=4,
        ),
        "footer": ParagraphStyle(
            "footer",
            fontSize=8,
            fontName="Helvetica",
            textColor=colors.HexColor("#aaaaaa"),
            alignment=TA_CENTER,
        ),
    }


def _kpi_table(kpis: dict, accent: str) -> Table:
    data = [
        ["KPI", "Value"],
        ["Total Revenue", f"${kpis['total_revenue']:,.2f}"],
        ["Total Orders", f"{kpis['total_orders']:,}"],
        ["Avg Order Value", f"${kpis['avg_order_value']:,.2f}"],
        ["Monthly Growth", f"{kpis['monthly_growth_pct']:+.1f}%"],
    ]
    if kpis.get("date_from"):
        data.append([
            "Date Range",
            f"{kpis['date_from'].strftime('%Y-%m-%d')} → {kpis['date_to'].strftime('%Y-%m-%d')}",
        ])

    t = Table(data, colWidths=[9 * cm, 9 * cm])
    accent_color = colors.HexColor(accent)
    t.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), accent_color),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 11),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F4F8FB"), colors.white]),
            ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 1), (-1, -1), 10),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ])
    )
    return t


def _products_table(products_df, accent: str) -> Table:
    if products_df is None or products_df.empty:
        return Paragraph("No product data available.", getSampleStyleSheet()["Normal"])

    rows = [["#", "Product", "Total Revenue"]]
    for i, row in products_df.iterrows():
        rows.append([str(i + 1), row["product"], f"${row['total_revenue']:,.2f}"])

    t = Table(rows, colWidths=[1.5 * cm, 12 * cm, 5 * cm])
    accent_color = colors.HexColor(accent)
    t.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), accent_color),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 10),
            ("ALIGN", (2, 0), (2, -1), "RIGHT"),
            ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F4F8FB"), colors.white]),
            ("FONTSIZE", (0, 1), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#DDDDDD")),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
    )
    return t


def _img_from_buf(buf, width=16 * cm) -> Image:
    if buf is None:
        return None
    buf.seek(0)
    img = Image(buf)
    aspect = img.imageHeight / float(img.imageWidth)
    img.drawWidth = width
    img.drawHeight = width * aspect
    return img


# ── Main builder ──────────────────────────────────────────────────────────────

def build_pdf(
    output_path: str,
    company: str,
    kpis: dict,
    monthly_series,
    products_df,
    regional_df,
    monthly_chart_buf,
    pie_chart_buf,
    regional_chart_buf,
    accent: str = "#2E86AB",
):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=f"{company} Sales Report",
        author="Sales PDF Report Generator",
    )

    S = _styles(accent)
    story = []
    accent_color = colors.HexColor(accent)
    hr = HRFlowable(width="100%", thickness=1.5, color=accent_color, spaceAfter=12)

    # ── Page 1 · Cover ────────────────────────────────────────────────────────
    story.append(Spacer(1, 5 * cm))
    story.append(Paragraph(company, S["cover_title"]))
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph("Sales Performance Report", S["cover_sub"]))
    if kpis.get("date_from"):
        date_range = (
            f"{kpis['date_from'].strftime('%B %d, %Y')} – "
            f"{kpis['date_to'].strftime('%B %d, %Y')}"
        )
        story.append(Paragraph(date_range, S["cover_sub"]))
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph(f"Generated: {date.today().strftime('%B %d, %Y')}", S["cover_sub"]))
    story.append(PageBreak())

    # ── Page 2 · KPI Summary ──────────────────────────────────────────────────
    story.append(Paragraph("KPI Summary", S["section_heading"]))
    story.append(hr)
    story.append(Spacer(1, 0.3 * cm))
    story.append(_kpi_table(kpis, accent))
    story.append(PageBreak())

    # ── Page 3 · Monthly Revenue Chart ────────────────────────────────────────
    story.append(Paragraph("Monthly Revenue", S["section_heading"]))
    story.append(hr)
    img = _img_from_buf(monthly_chart_buf)
    if img:
        story.append(img)
    story.append(PageBreak())

    # ── Page 4 · Top Products ─────────────────────────────────────────────────
    story.append(Paragraph("Top 10 Products", S["section_heading"]))
    story.append(hr)
    story.append(Spacer(1, 0.2 * cm))
    story.append(_products_table(products_df, accent))
    story.append(Spacer(1, 0.5 * cm))
    pie_img = _img_from_buf(pie_chart_buf, width=12 * cm)
    if pie_img:
        story.append(pie_img)
    story.append(PageBreak())

    # ── Page 5 · Regional Breakdown (optional) ────────────────────────────────
    if regional_df is not None and not regional_df.empty:
        story.append(Paragraph("Regional Breakdown", S["section_heading"]))
        story.append(hr)
        reg_img = _img_from_buf(regional_chart_buf)
        if reg_img:
            story.append(reg_img)

    doc.build(story)
    print(f"[✓] Report saved → {output_path}")
