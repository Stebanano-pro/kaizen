"""Historial y registro de ingresos y gastos."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from nicegui import ui
from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.core.exceptions import ConflictError, NotFoundError
from app.database.connection import get_database
from app.database.models.enums import TransactionType
from app.schemas.user import TransactionCreate, TransactionFilter
from app.services.category_service import CategoryService
from app.services.dto import CategoryDTO, TransactionDTO, UserDTO
from app.services.transaction_service import TransactionService
from app.ui.components.cards import empty_state, kind_badge, page_header
from app.ui.components.feedback import clear_error, error_label, show_error
from app.ui.page import authenticated_page
from app.utils.formatting import format_date, format_money
from app.utils.logging import get_logger
from app.utils.time import today_local
from app.utils.validation import first_validation_message

logger = get_logger(__name__)


def _category_options(
    categories: list[CategoryDTO],
    kind: TransactionType,
) -> dict[int, str]:
    return {
        category.id: category.name
        for category in categories
        if category.kind == kind
    }


@authenticated_page(path="/transactions", title="Transacciones", active="transactions")
def transactions_page(user: UserDTO) -> None:
    actions = page_header(
        eyebrow="Registro manual",
        title="Transacciones",
        subtitle=(
            "Registra, filtra y edita tus ingresos y gastos. El tipo de cada movimiento "
            "se deriva de la categoría seleccionada para mantener la información consistente."
        ),
    )

    try:
        with get_database().session() as session:
            categories = CategoryService(session).list(user.id)
    except SQLAlchemyError:
        logger.exception("No fue posible cargar categorías para transacciones")
        categories = []

    with actions:
        ui.button(
            "Nuevo movimiento",
            icon="add",
            on_click=lambda: open_create(),
        ).props("unelevated no-caps")

    state: dict[str, int | None] = {"editing_id": None, "deleting_id": None}
    visible_limit = {"value": 100}

    # ------------------------------------------------------------- filtros
    with ui.element("div").classes("kz-card kz-card-pad w-full"):
        ui.label("Filtros").classes("kz-card-title")
        ui.label("Acota el historial por fecha, tipo, categoría o descripción.").classes(
            "kz-card-caption"
        )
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
                ui.select(
                    {0: "Todas las categorías", **{c.id: c.name for c in categories}},
                    label="Categoría",
                    value=0,
                )
                .props("outlined dense options-dense")
                .classes("kz-field w-full")
            )
            filter_search = (
                ui.input("Buscar descripción", placeholder="Ej. mercado")
                .props("outlined dense clearable")
                .classes("kz-field w-full kz-filter-search")
            )
            with ui.element("div").classes("kz-filter-actions"):
                apply_button = ui.button("Aplicar", icon="filter_alt").props(
                    "unelevated no-caps dense"
                )
                clear_button = ui.button(icon="restart_alt").props(
                    "flat round dense color=grey-8 aria-label='Limpiar filtros'"
                ).tooltip("Limpiar filtros")
        filter_error = error_label()

    def update_filter_categories() -> None:
        selected_kind_raw = str(kind_filter.value or "")
        selected_kind = (
            TransactionType(selected_kind_raw) if selected_kind_raw else None
        )
        relevant = (
            categories
            if selected_kind is None
            else [category for category in categories if category.kind == selected_kind]
        )
        category_filter.set_options(
            {0: "Todas las categorías", **{c.id: c.name for c in relevant}}
        )
        category_filter.value = 0

    kind_filter.on_value_change(lambda _: update_filter_categories())

    def build_filters() -> TransactionFilter | None:
        try:
            selected_kind = (
                TransactionType(str(kind_filter.value))
                if kind_filter.value
                else None
            )
            category_id = int(category_filter.value or 0) or None
            return TransactionFilter(
                start_date=date_from.value or None,
                end_date=date_to.value or None,
                kind=selected_kind,
                category_id=category_id,
                search=filter_search.value or None,
                limit=visible_limit["value"],
            )
        except (ValueError, PydanticValidationError) as exc:
            if isinstance(exc, PydanticValidationError):
                show_error(filter_error, first_validation_message(exc))
            else:
                show_error(filter_error, "Revisa las fechas y el tipo seleccionado.")
            return None

    def apply_filters() -> None:
        clear_error(filter_error)
        visible_limit["value"] = 100
        transactions_body.refresh()

    def clear_filters() -> None:
        date_from.value = ""
        date_to.value = ""
        kind_filter.value = ""
        category_filter.value = 0
        filter_search.value = ""
        clear_error(filter_error)
        visible_limit["value"] = 100
        transactions_body.refresh()

    apply_button.on_click(apply_filters)
    clear_button.on_click(clear_filters)

    # -------------------------------------------------------------- diálogos
    with ui.dialog() as edit_dialog, ui.card().classes("kz-dialog-card"):
        dialog_title = ui.label("Nuevo movimiento").classes("kz-dialog-title")
        ui.label(
            "El tipo se valida contra la categoría. Los montos se guardan con dos decimales."
        ).classes("kz-dialog-caption").style("white-space: normal")
        with ui.element("div").classes("kz-form-grid").style("margin-top: 6px"):
            type_select = (
                ui.select(
                    {TransactionType.EXPENSE.value: "Gasto", TransactionType.INCOME.value: "Ingreso"},
                    label="Tipo",
                    value=TransactionType.EXPENSE.value,
                )
                .props("outlined dense options-dense")
                .classes("kz-field w-full")
            )
            category_select = (
                ui.select({}, label="Categoría")
                .props("outlined dense options-dense")
                .classes("kz-field w-full")
            )
            amount_input = (
                ui.number("Monto", min=0.01, step=0.01, precision=2, prefix="$")
                .props("outlined dense inputmode=decimal")
                .classes("kz-field w-full")
            )
            occurred_input = (
                ui.input("Fecha", value=today_local().isoformat())
                .props("outlined dense type=date")
                .classes("kz-field w-full")
            )
        description_input = (
            ui.input("Descripción", placeholder="Ej. Mercado semanal")
            .props("outlined dense maxlength=255")
            .classes("kz-field w-full")
        )
        dialog_error = error_label()

        def update_dialog_categories() -> None:
            try:
                kind = TransactionType(str(type_select.value))
            except ValueError:
                category_select.set_options({})
                category_select.value = None
                category_select.set_enabled(False)
                return
            options = _category_options(categories, kind)
            category_select.set_options(options)
            category_select.set_enabled(bool(options))
            if category_select.value not in options:
                category_select.value = next(iter(options), None)

        type_select.on_value_change(lambda _: update_dialog_categories())

        def save_transaction() -> None:
            clear_error(dialog_error)
            selected_category = category_select.value
            if not selected_category:
                show_error(
                    dialog_error,
                    "Selecciona una categoría. Si no hay opciones, crea primero "
                    "una categoría del tipo elegido.",
                )
                return
            if amount_input.value is None:
                show_error(dialog_error, "Ingresa un monto mayor que cero.")
                return
            try:
                payload = TransactionCreate(
                    category_id=int(selected_category),
                    amount=Decimal(str(amount_input.value)),
                    occurred_on=str(occurred_input.value or ""),
                    description=description_input.value or "",
                    kind=TransactionType(str(type_select.value)),
                )
            except (InvalidOperation, ValueError, PydanticValidationError) as exc:
                if isinstance(exc, PydanticValidationError):
                    show_error(dialog_error, first_validation_message(exc))
                else:
                    show_error(dialog_error, "Revisa el monto y la fecha ingresados.")
                return

            editing_id = state["editing_id"]
            try:
                with get_database().session() as session:
                    service = TransactionService(session)
                    if editing_id is None:
                        service.create(user.id, payload)
                    else:
                        service.update(user.id, int(editing_id), payload)
            except (ConflictError, NotFoundError) as exc:
                show_error(dialog_error, exc.message)
                return
            except SQLAlchemyError:
                logger.exception("Error de MySQL al guardar un movimiento")
                show_error(dialog_error, "No se pudo guardar el movimiento. Intenta nuevamente.")
                return

            edit_dialog.close()
            transactions_body.refresh()
            ui.notify(
                "Movimiento actualizado." if editing_id is not None else "Movimiento registrado.",
                type="positive",
            )

        with ui.row().classes("kz-form-actions"):
            ui.button("Cancelar", on_click=edit_dialog.close).props("flat no-caps color=grey-8")
            ui.button("Guardar movimiento", on_click=save_transaction).props(
                "unelevated no-caps"
            )

    def open_create() -> None:
        clear_error(dialog_error)
        if not categories:
            ui.notify(
                "No hay categorías disponibles. Crea una categoría antes de registrar "
                "un movimiento.",
                type="warning",
                multi_line=True,
            )
            return
        state["editing_id"] = None
        dialog_title.text = "Nuevo movimiento"
        default_kind = (
            TransactionType.EXPENSE
            if _category_options(categories, TransactionType.EXPENSE)
            else TransactionType.INCOME
        )
        type_select.value = default_kind.value
        update_dialog_categories()
        amount_input.value = None
        occurred_input.value = today_local().isoformat()
        description_input.value = ""
        edit_dialog.open()

    def open_edit(transaction: TransactionDTO) -> None:
        clear_error(dialog_error)
        state["editing_id"] = transaction.id
        dialog_title.text = "Editar movimiento"
        type_select.value = transaction.kind.value
        update_dialog_categories()
        category_select.value = transaction.category_id
        amount_input.value = float(transaction.amount)
        occurred_input.value = transaction.occurred_on.isoformat()
        description_input.value = transaction.description
        edit_dialog.open()

    with ui.dialog() as delete_dialog, ui.card().classes("kz-dialog-card"):
        ui.label("Eliminar movimiento").classes("kz-dialog-title")
        delete_message = ui.label("").classes("kz-dialog-caption").style("white-space: normal")
        with ui.row().classes("w-full justify-end gap-2").style("margin-top: 22px"):
            ui.button("Cancelar", on_click=delete_dialog.close).props("flat no-caps color=grey-8")
            ui.button(
                "Eliminar",
                on_click=lambda: (
                    delete_dialog.close(),
                    delete_transaction(int(state["deleting_id"] or 0)),
                ),
            ).props("unelevated no-caps color=negative")

    def open_delete(transaction: TransactionDTO) -> None:
        state["deleting_id"] = transaction.id
        delete_message.text = (
            f"¿Eliminar «{transaction.description}» del "
            f"{format_date(transaction.occurred_on)}? Esta acción no se puede deshacer."
        )
        delete_dialog.open()

    def delete_transaction(transaction_id: int) -> None:
        try:
            with get_database().session() as session:
                TransactionService(session).delete(user.id, transaction_id)
        except NotFoundError as exc:
            ui.notify(exc.message, type="negative")
            return
        except SQLAlchemyError:
            logger.exception("Error de MySQL al eliminar un movimiento")
            ui.notify("No se pudo eliminar el movimiento. Intenta nuevamente.", type="negative")
            return
        transactions_body.refresh()
        ui.notify("Movimiento eliminado.", type="positive")

    # ------------------------------------------------------------- historial
    @ui.refreshable
    def transactions_body() -> None:
        filters = build_filters()
        if filters is None:
            return
        try:
            with get_database().session() as session:
                service = TransactionService(session)
                transactions = service.list(user.id, filters)
                totals = service.totals(user.id, filters)
                has_any = service.has_any(user.id)
        except SQLAlchemyError:
            logger.exception("No fue posible listar transacciones del usuario %s", user.id)
            with ui.element("div").classes("kz-card kz-card-pad w-full"):
                empty_state(
                    icon="cloud_off",
                    title="No se pudo cargar el historial",
                    message="Verifica la conexión con MySQL y recarga la página.",
                )
            return

        with ui.element("div").classes("kz-summary-strip w-full"):
            for label, value, css in (
                ("Movimientos", str(totals.count), ""),
                ("Ingresos", format_money(totals.income), "kz-value-positive"),
                ("Gastos", format_money(totals.expense), "kz-value-negative"),
                ("Balance", format_money(totals.balance), "kz-value-positive" if totals.balance >= 0 else "kz-value-negative"),
            ):
                with ui.element("div").classes("kz-summary-item"):
                    ui.label(label).classes("kz-summary-label")
                    ui.label(value).classes(f"kz-summary-value {css}".strip())

        if not has_any:
            with ui.element("div").classes("kz-card w-full"):
                empty_state(
                    icon="receipt_long",
                    title="Tu historial está vacío",
                    message=(
                        "Registra tu primer ingreso o gasto. Kaizen ya creó categorías "
                        "iniciales editables para que puedas empezar."
                    ),
                    action_label="Registrar movimiento",
                    on_action=open_create,
                )
            return

        if not transactions:
            with ui.element("div").classes("kz-card w-full"):
                empty_state(
                    icon="filter_alt_off",
                    title="No hay movimientos con estos filtros",
                    message="Prueba con otro periodo, tipo o categoría.",
                    action_label="Limpiar filtros",
                    on_action=clear_filters,
                )
            return

        with ui.element("div").classes("kz-card kz-card-pad w-full"):
            with ui.element("div").classes("kz-card-head"):
                with ui.element("div"):
                    ui.label("Historial de movimientos").classes("kz-card-title")
                    ui.label(
                        f"{len(transactions)} de {totals.count} movimientos visibles"
                    ).classes("kz-card-caption")
                if totals.count > len(transactions):
                    ui.button(
                        "Mostrar más",
                        icon="expand_more",
                        on_click=lambda: _show_more(),
                    ).props("flat no-caps dense color=primary")
            with ui.element("div").classes("kz-list-head kz-tx-head"):
                ui.label("Fecha")
                ui.label("Descripción")
                ui.label("Categoría")
                ui.label("Monto").style("text-align:right")
                ui.label("Acciones").style("text-align:right")
            for transaction in transactions:
                with ui.element("div").classes("kz-tx-row"):
                    ui.label(format_date(transaction.occurred_on)).classes("kz-tx-date")
                    with ui.element("div").classes("kz-tx-desc"):
                        ui.label(transaction.description).classes("kz-tx-desc-main")
                    with ui.element("div").classes("kz-tx-cat"):
                        kind_badge(transaction.kind)
                        ui.label(transaction.category_name).style(
                            "display:block;font-size:10.5px;color:var(--kz-muted);"
                            "margin-top:3px;overflow:hidden;text-overflow:ellipsis;"
                            "white-space:nowrap;"
                        )
                    sign = "+" if transaction.kind == TransactionType.INCOME else "−"
                    color = (
                        "var(--kz-positive)"
                        if transaction.kind == TransactionType.INCOME
                        else "var(--kz-negative)"
                    )
                    ui.label(f"{sign} {format_money(transaction.amount)}").classes(
                        "kz-tx-amount"
                    ).style(f"color: {color};")
                    with ui.element("div").classes("kz-tx-actions"):
                        ui.button(
                            icon="edit",
                            on_click=lambda t=transaction: open_edit(t),
                        ).props("flat round dense size=sm aria-label='Editar movimiento'").tooltip(
                            "Editar"
                        )
                        ui.button(
                            icon="delete_outline",
                            on_click=lambda t=transaction: open_delete(t),
                        ).props(
                            "flat round dense size=sm aria-label='Eliminar movimiento'"
                        ).tooltip("Eliminar")
            ui.label(
                "Se muestran primero los movimientos más recientes. Usa los filtros para "
                "acotar el periodo."
            ).classes("kz-help").style("margin-top: 12px")

    def _show_more() -> None:
        visible_limit["value"] = min(500, int(visible_limit["value"]) + 100)
        transactions_body.refresh()

    transactions_body()


__all__ = ["transactions_page"]
