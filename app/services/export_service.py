"""Generación de reportes financieros en Excel (.xlsx) y PDF (RF08).

Los archivos se construyen en memoria a partir de las transacciones reales del
usuario. No se generan datos de ejemplo ni archivos vacíos: la interfaz solo
permite descargar cuando hay movimientos en el filtro seleccionado.
"""

from __future__ import annotations

import html
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.database.models.enums import TransactionType
from app.services.dto import TransactionDTO, TransactionTotals
from app.utils.formatting import format_date, format_money
from app.utils.time import today_local

MONEY_FORMAT = "#,##0.00"
HEADER_FILL = PatternFill("solid", fgColor="0C5C51")
SOFT_FILL = PatternFill("solid", fgColor="F3F7F4")
THIN = Side(style="thin", color="DDE5DE")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


@dataclass(frozen=True, slots=True)
class ReportContext:
    user_name: str
    user_email: str
    period_label: str
    filters_label: str
    transactions: tuple[TransactionDTO, ...]
    totals: TransactionTotals
    generated_at: datetime = field(default_factory=datetime.now)

    @property
    def count(self) -> int:
        return len(self.transactions)

    def category_rows(self) -> list[tuple[str, str, int, Decimal]]:
        buckets: dict[tuple[TransactionType, str], list] = {}
        for item in self.transactions:
            key = (item.kind, item.category_name)
            bucket = buckets.setdefault(key, [0, Decimal("0.00")])
            bucket[0] += 1
            bucket[1] += item.amount
        rows = [
            (kind.label, name, count, total.quantize(Decimal("0.01")))
            for (kind, name), (count, total) in buckets.items()
        ]
        rows.sort(key=lambda row: (row[0], -row[3]))
        return rows


def report_filename(extension: str, *, generated_at: datetime | None = None) -> str:
    stamp = (generated_at or datetime.now()).strftime("%Y%m%d_%H%M")
    return f"kaizen_reporte_{stamp}.{extension.lstrip('.')}"


def _pdf_safe(value: str) -> str:
    """Reduce caracteres no representables por las fuentes base de PDF."""
    replacements = {
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
    }
    for original, replacement in replacements.items():
        value = value.replace(original, replacement)
    return value.encode("cp1252", "replace").decode("cp1252")


def build_excel_report(context: ReportContext) -> bytes:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Movimientos"

    title_font = Font(name="Calibri", size=16, bold=True, color="0C5C51")
    label_font = Font(name="Calibri", size=10, bold=True, color="35433E")
    normal_font = Font(name="Calibri", size=10, color="35433E")
    header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")

    sheet["A1"] = "Kaizen - Reporte financiero"
    sheet["A1"].font = title_font
    metadata = [
        ("Usuario", f"{context.user_name} <{context.user_email}>"),
        ("Periodo", context.period_label),
        ("Filtros", context.filters_label),
        ("Generado", context.generated_at.strftime("%Y-%m-%d %H:%M")),
    ]
    row = 2
    for label, value in metadata:
        sheet.cell(row=row, column=1, value=label).font = label_font
        sheet.cell(row=row, column=2, value=value).font = normal_font
        row += 1

    header_row = 7
    headers = ["Fecha", "Tipo", "Categoría", "Descripción", "Monto", "Moneda"]
    for index, header in enumerate(headers, start=1):
        cell = sheet.cell(row=header_row, column=index, value=header)
        cell.font = header_font
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="left", vertical="center")
        cell.border = BORDER
    sheet.row_dimensions[header_row].height = 20

    first_data_row = header_row + 1
    for offset, item in enumerate(context.transactions):
        current = first_data_row + offset
        values = [
            format_date(item.occurred_on),
            item.kind.label,
            item.category_name,
            item.description,
            item.amount,
            "COP",
        ]
        for index, value in enumerate(values, start=1):
            cell = sheet.cell(row=current, column=index, value=value)
            cell.font = normal_font
            cell.border = BORDER
            if index == 5:
                cell.number_format = MONEY_FORMAT
                cell.alignment = Alignment(horizontal="right")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="top")

    summary_start = first_data_row + len(context.transactions) + 1
    summary_rows = [
        ("Ingresos", context.totals.income),
        ("Gastos", context.totals.expense),
        ("Balance", context.totals.balance),
        ("Movimientos", context.totals.count),
    ]
    sheet.cell(row=summary_start, column=4, value="Resumen del reporte").font = Font(
        name="Calibri", size=11, bold=True, color="0C5C51"
    )
    for offset, (label, value) in enumerate(summary_rows, start=1):
        label_cell = sheet.cell(row=summary_start + offset, column=4, value=label)
        value_cell = sheet.cell(row=summary_start + offset, column=5, value=value)
        label_cell.font = label_font
        label_cell.fill = SOFT_FILL
        value_cell.font = Font(name="Calibri", size=10, bold=True, color="35433E")
        value_cell.fill = SOFT_FILL
        if label != "Movimientos":
            value_cell.number_format = MONEY_FORMAT
        value_cell.alignment = Alignment(horizontal="right")

    widths = [14, 12, 24, 46, 16, 10]
    for index, width in enumerate(widths, start=1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    sheet.freeze_panes = f"A{first_data_row}"
    if context.transactions:
        sheet.auto_filter.ref = (
            f"A{header_row}:F{first_data_row + len(context.transactions) - 1}"
        )

    detail = workbook.create_sheet("Resumen por categoría")
    detail["A1"] = "Resumen por categoría"
    detail["A1"].font = title_font
    detail_headers = ["Tipo", "Categoría", "Movimientos", "Total"]
    for index, header in enumerate(detail_headers, start=1):
        cell = detail.cell(row=3, column=index, value=header)
        cell.font = header_font
        cell.fill = HEADER_FILL
        cell.border = BORDER
    for offset, (kind_label, name, count, total) in enumerate(context.category_rows()):
        current = 4 + offset
        for index, value in enumerate((kind_label, name, count, total), start=1):
            cell = detail.cell(row=current, column=index, value=value)
            cell.font = normal_font
            cell.border = BORDER
            if index == 4:
                cell.number_format = MONEY_FORMAT
    for index, width in enumerate([14, 30, 14, 18], start=1):
        detail.column_dimensions[get_column_letter(index)].width = width

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def build_pdf_report(context: ReportContext) -> bytes:
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=18 * mm,
        bottomMargin=16 * mm,
        title=f"Kaizen - Reporte financiero {context.period_label}",
        author="Kaizen",
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "KaizenTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0C5C51"),
        alignment=0,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "KaizenSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#5D6B67"),
    )
    section_style = ParagraphStyle(
        "KaizenSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#0C5C51"),
        spaceBefore=10,
        spaceAfter=4,
    )
    cell_style = ParagraphStyle(
        "KaizenCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.6,
        leading=9.4,
        textColor=colors.HexColor("#35433E"),
    )

    story = [
        Paragraph("Kaizen - Reporte financiero", title_style),
        Paragraph(
            _pdf_safe(
                f"Usuario: {context.user_name} ({context.user_email})<br/>"
                f"Periodo: {context.period_label}<br/>"
                f"Filtros: {context.filters_label}<br/>"
                f"Generado: {context.generated_at.strftime('%Y-%m-%d %H:%M')}"
            ),
            subtitle_style,
        ),
        Spacer(1, 6),
        Paragraph("Detalle de movimientos", section_style),
    ]

    table_data = [
        [
            Paragraph("<b>Fecha</b>", cell_style),
            Paragraph("<b>Tipo</b>", cell_style),
            Paragraph("<b>Categoría</b>", cell_style),
            Paragraph("<b>Descripción</b>", cell_style),
            Paragraph("<b>Monto</b>", cell_style),
        ]
    ]
    for item in context.transactions:
        table_data.append(
            [
                Paragraph(format_date(item.occurred_on), cell_style),
                Paragraph(item.kind.label, cell_style),
                Paragraph(_pdf_safe(html.escape(item.category_name)), cell_style),
                Paragraph(_pdf_safe(html.escape(item.description)), cell_style),
                Paragraph(format_money(item.amount), cell_style),
            ]
        )

    table = Table(
        table_data,
        colWidths=[24 * mm, 16 * mm, 33 * mm, 71 * mm, 30 * mm],
        repeatRows=1,
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0C5C51")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DDE5DE")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAF7")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    story.append(table)

    story.append(Paragraph("Resumen", section_style))
    summary_data = [
        ["Ingresos", format_money(context.totals.income)],
        ["Gastos", format_money(context.totals.expense)],
        ["Balance", format_money(context.totals.balance)],
        ["Movimientos", str(context.totals.count)],
    ]
    summary = Table(summary_data, colWidths=[45 * mm, 45 * mm], hAlign="LEFT")
    summary.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F3F7F4")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DDE5DE")),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("FONTNAME", (1, 2), (1, 2), "Helvetica-Bold"),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(summary)

    if context.category_rows():
        story.append(Paragraph("Distribución por categoría", section_style))
        category_data = [["Tipo", "Categoría", "Movimientos", "Total"]]
        for kind_label, name, count, total in context.category_rows():
            category_data.append(
                [kind_label, _pdf_safe(name), str(count), format_money(total)]
            )
        category_table = Table(
            category_data,
            colWidths=[22 * mm, 70 * mm, 28 * mm, 44 * mm],
            repeatRows=1,
        )
        category_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#415B9B")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#DDE5DE")),
                    ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]
            )
        )
        story.append(category_table)

    story.append(Spacer(1, 8))
    story.append(
        Paragraph(
            _pdf_safe(
                "Reporte generado por Kaizen con movimientos registrados manualmente "
                "por el usuario. No contiene datos bancarios ni movimientos ficticios."
            ),
            subtitle_style,
        )
    )

    def _footer(canvas, doc) -> None:  # type: ignore[no-untyped-def]
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(colors.HexColor("#7B8783"))
        canvas.drawString(16 * mm, 9 * mm, "Kaizen - Finanzas personales")
        canvas.drawRightString(
            A4[0] - 16 * mm,
            9 * mm,
            f"Página {doc.page}",
        )
        canvas.restoreState()

    document.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return buffer.getvalue()


__all__ = [
    "ReportContext",
    "build_excel_report",
    "build_pdf_report",
    "report_filename",
]
