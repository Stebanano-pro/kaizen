"""Reportes financieros y exportación a Excel/PDF (RF08)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from nicegui import ui
from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.database.connection import get_database
from app.database.models.enums import TransactionType
from app.schemas.user import TransactionFilter
from app.services.category_service import CategoryService
from app.services.dto import CategoryDTO, CategoryTotal, FinanceSummary, TransactionDTO, TransactionTotals, UserDTO
from app.services.export_service import (
    ReportContext,
    build_excel_report,
    build_pdf_report,
    report_filename,
)
from app.services.transaction_service import TransactionService
from app.ui.components.cards import empty_state, kind_badge, page_header
from app.ui.components.charts import expense_donut, income_expense_bar
from app.ui.components.feedback import clear_error, error_label, show_error
from app.ui.page import authenticated_page
from app.utils.formatting import format_date, format_money
from app.utils.logging import get_logger
from app.utils.validation import first_validation_message

logger = get_logger(__name__)


def _category_breakdown(transactions: list[TransactionDTO]) -> tuple[CategoryTotal, ...]:
    buckets: dict[tuple[int, str], list] = {}
    for item in transactions:
        if item.kind is not TransactionType.EXPENSE:
            continue
        bucket = buckets.setdefault((item.category_id, item.category_name), [0, Decimal("0.00")])
        bucket[0] += 1
        bucket[1] += item.amount
    rows = [
        CategoryTotal(
            category_id=category_id,
            name=name,
            total=total.quantize(Decimal("0.01")),
            count=count,
        )
        for (category_id, name), (count, total) in buckets.items()
    ]
    rows.sort(key=lambda row: row.total, reverse=True)
    return tuple(rows)


@authenticated_page(path="/reports", title="Reportes", active="reports")
def reports_page(user: UserDTO) -> None:
    page_header(
        eyebrow="Análisis",
        title="Reportes",
        subtitle=(
            "Consulta el balance del periodo y descarga el detalle de tus movimientos "
            "en Excel o PDF. Los archivos se generan solo con tus datos reales."
        ),
    )

    try:
        with get_database().session() as session:
            categories = CategoryService(session).list(user.id)
    except SQLAlchemyError:
        logger.exception("No fue posible cargar categorías para reportes")
        categories = []

    def category_options() -> dict[int, str]:
        return {0: "Todas las categorías", **{category.id: category.name for category in categories}}

    with ui.element("div").classes("kz-card kz-card-pad w-full"):
        ui.label("Filtros del reporte").classes("kz-card-title")
        ui.label(
            "Acota el periodo, el tipo o la categoría. La exportación incluye todos "
            "los movimientos que coincidan con estos filtros."
        ).classes("kz-card-caption")
        with ui.element("div").classes("kz-filters").style("margin-top: 16px"):
            date_from = (
                ui.input("Desde")
                .props("outlined dense type=date")
                .classes("kz-field w-full")
            )
            date_to = (
                ui.input("Hasta")
                .props("outlined dense type=date")
                .classes("kz-field w-full")
            )
            kind_filter = (
                ui.select(
                    {"": "Todos", "expense": "Gastos", "income": "Ingresos"},
                    label="Tipo",
                    value="",
                )
                .props("outlined dense options-dense")
                .classes("kz-field w-full")
            )
            category_filter = (
                ui.select(category_options(), label="Categoría", value=0)
                .props("outlined dense options-dense")
                .classes("kz-field w-full")
            )
            filter_search = (
                ui.input("Buscar descripción", placeholder="Ej. arriendo")
                .props("outlined dense clearable")
                .classes("kz-field w-full kz-filter-search")
            )
            with ui.element("div").classes("kz-filter-actions"):
                ui.button("Aplicar", icon="filter_alt", on_click=lambda: report_body.refresh()).props(
                    "unelevated no-caps dense"
                )
                ui.button(
                    icon="restart_alt",
                    on_click=lambda: clear_filters(),
                ).props(
                    "flat round dense color=grey-8 aria-label='Limpiar filtros'"
                ).tooltip("Limpiar filtros")
        filter_error = error_label()

    def update_filter_categories() -> None:
        selected_kind_raw = str(kind_filter.value or "")
        try:
            selected_kind = TransactionType(selected_kind_raw) if selected_kind_raw else None
        except ValueError:
            selected_kind = None
        relevant = (
            categories
            if selected_kind is None
            else [category for category in categories if category.kind == selected_kind]
        )
        category_filter.set_options(
            {0: "Todas las categorías", **{category.id: category.name for category in relevant}}
        )
        category_filter.value = 0

    kind_filter.on_value_change(lambda _: update_filter_categories())

    def clear_filters() -> None:
        date_from.value = ""
        date_to.value = ""
        kind_filter.value = ""
        category_filter.value = 0
        filter_search.value = ""
        clear_error(filter_error)
        report_body.refresh()

    def build_filters() -> tuple[TransactionFilter, str, str] | None:
        try:
            selected_kind = (
                TransactionType(str(kind_filter.value)) if kind_filter.value else None
            )
            category_id = int(category_filter.value or 0) or None
            filters = TransactionFilter(
                start_date=date_from.value or None,
                end_date=date_to.value or None,
                kind=selected_kind,
                category_id=category_id,
                search=filter_search.value or None,
            )
        except (ValueError, PydanticValidationError) as exc:
            if isinstance(exc, PydanticValidationError):
                show_error(filter_error, first_validation_message(exc))
            else:
                show_error(filter_error, "Revisa las fechas y el tipo seleccionado.")
            return None

        start: date | None = filters.start_date
        end: date | None = filters.end_date
        if start and end:
            period_label = f"{format_date(start)} - {format_date(end)}"
        elif start:
            period_label = f"Desde {format_date(start)}"
        elif end:
            period_label = f"Hasta {format_date(end)}"
        else:
            period_label = "Historial completo"

        parts: list[str] = []
        if filters.kind is not None:
            parts.append(f"Tipo: {filters.kind.label}")
        if filters.category_id is not None:
            name = next(
                (item.name for item in categories if item.id == filters.category_id),
                "Categoría seleccionada",
            )
            parts.append(f"Categoría: {name}")
        if filters.search:
            parts.append(f"Texto: «{filters.search}»")
        filters_label = " | ".join(parts) if parts else "Sin filtros adicionales"
        return filters, period_label, filters_label

    export_state: dict[str, object] = {
        "transactions": [],
        "totals": TransactionTotals(),
        "period_label": "",
        "filters_label": "",
    }

    def _context() -> ReportContext | None:
        transactions = export_state.get("transactions")
        if not isinstance(transactions, list) or not transactions:
            ui.notify(
                "No hay movimientos para exportar con los filtros seleccionados.",
                type="warning",
            )
            return None
        return ReportContext(
            user_name=user.full_name,
            user_email=user.email,
            period_label=str(export_state["period_label"]),
            filters_label=str(export_state["filters_label"]),
            transactions=tuple(transactions),
            totals=export_state["totals"],  # type: ignore[arg-type]
        )

    def download_excel() -> None:
        context = _context()
        if context is None:
            return
        try:
            content = build_excel_report(context)
        except Exception:
            logger.exception("No se pudo generar el reporte Excel")
            ui.notify("No se pudo generar el archivo Excel. Intenta nuevamente.", type="negative")
            return
        ui.download(content, report_filename("xlsx", generated_at=context.generated_at))
        ui.notify("Reporte Excel generado.", type="positive")

    def download_pdf() -> None:
        context = _context()
        if context is None:
            return
        try:
            content = build_pdf_report(context)
        except Exception:
            logger.exception("No se pudo generar el reporte PDF")
            ui.notify("No se pudo generar el archivo PDF. Intenta nuevamente.", type="negative")
            return
        ui.download(content, report_filename("pdf", generated_at=context.generated_at))
        ui.notify("Reporte PDF generado.", type="positive")

    @ui.refreshable
    def report_body() -> None:
        built = build_filters()
        if built is None:
            return
        filters, period_label, filters_label = built
        try:
            with get_database().session() as session:
                service = TransactionService(session)
                transactions = service.list_for_export(user.id, filters)
                totals = service.totals(user.id, filters)
        except SQLAlchemyError:
            logger.exception("No fue posible construir el reporte del usuario %s", user.id)
            with ui.element("div").classes("kz-card kz-card-pad w-full"):
                empty_state(
                    icon="cloud_off",
                    title="No se pudo cargar el reporte",
                    message="Verifica la conexión con MySQL y recarga la página.",
                )
            return

        export_state["transactions"] = transactions
        export_state["totals"] = totals
        export_state["period_label"] = period_label
        export_state["filters_label"] = filters_label

        with ui.element("div").classes("kz-summary-strip w-full"):
            for label, value, css in (
                ("Movimientos", str(totals.count), ""),
                ("Ingresos", format_money(totals.income), "kz-value-positive"),
                ("Gastos", format_money(totals.expense), "kz-value-negative"),
                (
                    "Balance",
                    format_money(totals.balance),
                    "kz-value-positive" if totals.balance >= 0 else "kz-value-negative",
                ),
            ):
                with ui.element("div").classes("kz-summary-item"):
                    ui.label(label).classes("kz-summary-label")
                    ui.label(value).classes(f"kz-summary-value {css}".strip())

        if not transactions:
            with ui.element("div").classes("kz-card w-full"):
                empty_state(
                    icon="file_download_off",
                    title="No hay movimientos para este reporte",
                    message=(
                        "Ajusta el periodo o registra movimientos. Kaizen no genera "
                        "archivos vacíos ni datos de ejemplo."
                    ),
                    action_label="Limpiar filtros",
                    on_action=clear_filters,
                )
            return

        breakdown = _category_breakdown(transactions)
        chart_summary = FinanceSummary(
            income=totals.income,
            expense=totals.expense,
            count=totals.count,
            by_category=breakdown,
        )
        with ui.element("div").classes("kz-report-charts"):
            with ui.element("div").classes("kz-card kz-card-pad"):
                with ui.element("div").classes("kz-card-head"):
                    with ui.element("div"):
                        ui.label("Ingresos vs. gastos").classes("kz-card-title")
                        ui.label(period_label).classes("kz-card-caption")
                with ui.element("div").classes("kz-chart-wrap w-full"):
                    ui.plotly(income_expense_bar(chart_summary)).classes("w-full").style(
                        "height: 280px"
                    )
            with ui.element("div").classes("kz-card kz-card-pad"):
                with ui.element("div").classes("kz-card-head"):
                    with ui.element("div"):
                        ui.label("Gastos por categoría").classes("kz-card-title")
                        ui.label("Distribución del reporte filtrado").classes("kz-card-caption")
                if breakdown:
                    with ui.element("div").classes("kz-chart-wrap w-full"):
                        ui.plotly(expense_donut(chart_summary)).classes("w-full").style(
                            "height: 280px"
                        )
                else:
                    empty_state(
                        icon="donut_large",
                        title="Sin gastos en el reporte",
                        message="El filtro actual no incluye gastos por categoría.",
                    )

        with ui.element("div").classes("kz-card kz-card-pad w-full"):
            with ui.element("div").classes("kz-card-head"):
                with ui.element("div"):
                    ui.label("Detalle del reporte").classes("kz-card-title")
                    ui.label(
                        f"{len(transactions)} movimientos · {period_label} · {filters_label}"
                    ).classes("kz-card-caption")
                with ui.row().classes("gap-2").style("flex-wrap: wrap"):
                    ui.button("Excel (.xlsx)", icon="table_view", on_click=download_excel).props(
                        "unelevated no-caps dense"
                    )
                    ui.button("PDF (.pdf)", icon="picture_as_pdf", on_click=download_pdf).props(
                        "outline no-caps dense color=primary"
                    )
            with ui.element("div").classes("kz-report-head"):
                ui.label("Fecha")
                ui.label("Descripción")
                ui.label("Categoría")
                ui.label("Monto").style("text-align:right")
            for item in transactions[:10]:
                with ui.element("div").classes("kz-report-row"):
                    ui.label(format_date(item.occurred_on)).classes("kz-report-date")
                    ui.label(item.description).classes("kz-report-desc")
                    with ui.row().classes("items-center gap-2 no-wrap"):
                        kind_badge(item.kind)
                        ui.label(item.category_name).classes("kz-report-cat")
                    sign = "+" if item.kind is TransactionType.INCOME else "−"
                    ui.label(f"{sign} {format_money(item.amount)}").classes("kz-report-amount").style(
                        "color: "
                        + (
                            "var(--kz-positive)"
                            if item.kind is TransactionType.INCOME
                            else "var(--kz-negative)"
                        )
                    )
            if len(transactions) > 10:
                ui.label(
                    f"La vista previa muestra 10 de {len(transactions)} movimientos. "
                    "El archivo exportado incluye todos los registros filtrados."
                ).classes("kz-help").style("margin-top: 12px")

    report_body()


__all__ = ["reports_page"]
