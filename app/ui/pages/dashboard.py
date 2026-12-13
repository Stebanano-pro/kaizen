"""Dashboard principal con datos reales del usuario."""

from __future__ import annotations

from nicegui import ui
from sqlalchemy.exc import SQLAlchemyError

from app.database.connection import get_database
from app.database.models.enums import TransactionType
from app.services.dashboard_service import DashboardService
from app.services.dto import UserDTO
from app.ui.components.cards import empty_state, kind_badge, page_header, stat_card
from app.ui.components.charts import expense_donut, income_expense_bar
from app.ui.page import authenticated_page
from app.utils.formatting import first_name, format_date, format_money
from app.utils.logging import get_logger
from app.utils.periods import PERIOD_OPTIONS, resolve_period

logger = get_logger(__name__)


@authenticated_page(path="/dashboard", title="Dashboard", active="dashboard")
def dashboard_page(user: UserDTO) -> None:
    actions = page_header(
        eyebrow="Panorama financiero",
        title=f"Hola, {first_name(user.full_name)}",
        subtitle=(
            "Consulta tus ingresos, gastos y balance del periodo. "
            "Los indicadores se calculan únicamente con los movimientos que registras."
        ),
    )

    with actions:
        period_select = (
            ui.select(PERIOD_OPTIONS, value="current_month")
            .props("outlined dense options-dense")
            .classes("kz-field")
            .style("min-width: 168px")
            .tooltip("Periodo de análisis")
        )
        ui.button("Nuevo movimiento", icon="add", on_click=lambda: ui.navigate.to("/transactions")).props(
            "unelevated no-caps"
        )

    def _period_hint(period_label: str) -> str:
        return period_label

    @ui.refreshable
    def dashboard_body() -> None:
        period = resolve_period(str(period_select.value or "current_month"))
        try:
            with get_database().session() as session:
                service = DashboardService(session)
                summary = service.summary(user.id, period)
                recent = service.recent(user.id, limit=5)
                has_any = service.has_any(user.id)
        except SQLAlchemyError:
            logger.exception("No fue posible cargar el dashboard para el usuario %s", user.id)
            with ui.element("div").classes("kz-card kz-card-pad w-full"):
                empty_state(
                    icon="cloud_off",
                    title="No se pudo cargar la información",
                    message=(
                        "La base de datos MySQL no respondió. Verifica que el servidor "
                        "esté activo y recarga la página."
                    ),
                )
            return

        with ui.row().classes("w-full items-center justify-between no-wrap").style(
            "gap: 8px; flex-wrap: wrap"
        ):
            ui.label(period.range_label).classes("kz-help")
            ui.label(_period_hint(period.label)).classes("kz-badge kz-badge-neutral")

        with ui.element("div").classes("kz-grid-stats"):
            stat_card(
                label="Ingresos",
                value=format_money(summary.income),
                icon="trending_up",
                hint="Dinero que entró en el periodo",
                tone="income",
            )
            stat_card(
                label="Gastos",
                value=format_money(summary.expense),
                icon="trending_down",
                hint="Dinero que salió en el periodo",
                tone="expense",
            )
            balance_class = "kz-value-negative" if summary.balance < 0 else "kz-value-positive"
            stat_card(
                label="Balance disponible",
                value=format_money(summary.balance),
                icon="account_balance_wallet",
                hint="Ingresos menos gastos",
                tone="balance",
                value_class=balance_class,
            )
            stat_card(
                label="Transacciones",
                value=str(summary.count),
                icon="receipt_long",
                hint="Movimientos registrados en el periodo",
                tone="count",
                value_class="small",
            )

        if not has_any:
            with ui.element("div").classes("kz-card kz-card-pad w-full"):
                with ui.row().classes("w-full items-start no-wrap").style("gap: 18px"):
                    with ui.element("div").classes("kz-placeholder-icon"):
                        ui.icon("rocket_launch")
                    with ui.element("div").style("min-width: 0"):
                        ui.label("Tu punto de partida").classes("kz-card-title")
                        ui.label(
                            "Aún no tienes movimientos. Kaizen creó categorías iniciales "
                            "editables para que puedas registrar tu primer ingreso o gasto "
                            "sin configurar todo desde cero."
                        ).classes("kz-page-subtitle").style("margin-top: 5px")
                        with ui.row().classes("gap-2").style("margin-top: 14px; flex-wrap: wrap"):
                            ui.button(
                                "Registrar primer movimiento",
                                icon="add",
                                on_click=lambda: ui.navigate.to("/transactions"),
                            ).props("unelevated no-caps")
                            ui.button(
                                "Revisar categorías",
                                icon="category",
                                on_click=lambda: ui.navigate.to("/categories"),
                            ).props("flat no-caps color=primary")
            return

        with ui.element("div").classes("kz-card kz-card-pad w-full"):
            with ui.element("div").classes("kz-card-head"):
                with ui.element("div"):
                    ui.label("Ingresos vs. gastos").classes("kz-card-title")
                    ui.label(
                        "Comparación del periodo seleccionado con datos reales"
                    ).classes("kz-card-caption")
            with ui.element("div").classes("kz-chart-wrap w-full"):
                ui.plotly(income_expense_bar(summary)).classes("w-full").style(
                    "height: 280px"
                )

        with ui.element("div").classes("kz-dashboard-main"):
            with ui.element("div").classes("kz-card kz-card-pad"):
                with ui.element("div").classes("kz-card-head"):
                    with ui.element("div"):
                        ui.label("Gastos por categoría").classes("kz-card-title")
                        ui.label("Distribución del periodo seleccionado").classes(
                            "kz-card-caption"
                        )
                if summary.by_category:
                    with ui.element("div").classes("kz-chart-wrap w-full"):
                        ui.plotly(expense_donut(summary)).classes("w-full").style(
                            "height: 300px"
                        )
                else:
                    empty_state(
                        icon="donut_large",
                        title="Sin gastos en este periodo",
                        message=(
                            "Cuando registres un gasto, aquí verás cómo se distribuye "
                            "entre tus categorías."
                        ),
                        action_label="Registrar gasto",
                        on_action=lambda: ui.navigate.to("/transactions"),
                    )

            with ui.element("div").classes("kz-card kz-card-pad"):
                with ui.element("div").classes("kz-card-head"):
                    with ui.element("div"):
                        ui.label("Movimientos recientes").classes("kz-card-title")
                        ui.label("Los últimos registros de tu cuenta").classes(
                            "kz-card-caption"
                        )
                    ui.button(icon="arrow_forward", on_click=lambda: ui.navigate.to("/transactions")).props(
                        "flat round dense color=primary aria-label='Ver todas las transacciones'"
                    ).tooltip("Ver todas")
                if not recent:
                    empty_state(
                        icon="receipt_long",
                        title="Aún no hay movimientos",
                        message="Registra tu primer ingreso o gasto para comenzar.",
                        action_label="Registrar movimiento",
                        on_action=lambda: ui.navigate.to("/transactions"),
                    )
                else:
                    with ui.column().classes("w-full gap-0"):
                        for transaction in recent:
                            with ui.element("div").classes("kz-list-row-dashboard").style(
                                "display:grid;grid-template-columns:1fr auto;gap:4px 12px;"
                                "padding:11px 2px;border-bottom:1px solid #EEF1ED;"
                            ):
                                ui.label(transaction.description).style(
                                    "font-size:12.5px;font-weight:600;color:var(--kz-ink);"
                                    "overflow:hidden;text-overflow:ellipsis;white-space:nowrap;"
                                )
                                ui.label(format_money(transaction.amount)).style(
                                    "font-size:12.5px;font-weight:700;text-align:right;"
                                    "font-variant-numeric:tabular-nums;"
                                    + (
                                        "color:var(--kz-positive);"
                                        if transaction.kind == TransactionType.INCOME
                                        else "color:var(--kz-negative);"
                                    )
                                )
                                with ui.row().classes("items-center gap-2 no-wrap"):
                                    kind_badge(transaction.kind)
                                    ui.label(transaction.category_name).style(
                                        "font-size:10.5px;color:var(--kz-muted);"
                                        "overflow:hidden;text-overflow:ellipsis;white-space:nowrap;"
                                    )
                                ui.label(format_date(transaction.occurred_on)).style(
                                    "font-size:10.5px;color:var(--kz-muted);text-align:right;"
                                )

    period_select.on_value_change(lambda _: dashboard_body.refresh())
    dashboard_body()


__all__ = ["dashboard_page"]
