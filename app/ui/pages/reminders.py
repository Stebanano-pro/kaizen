"""Panel de recordatorios de pago (RF10)."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from nicegui import ui
from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.core.exceptions import ConflictError, NotFoundError
from app.database.connection import get_database
from app.database.models.enums import ReminderStatus
from app.schemas.user import ReminderCreate, ReminderPayment, ReminderUpdate
from app.services.category_service import CategoryService
from app.services.dto import CategoryDTO, ReminderDTO, UserDTO
from app.services.reminder_service import ReminderService
from app.ui.components.cards import empty_state, page_header
from app.ui.components.feedback import clear_error, error_label, show_error
from app.ui.page import authenticated_page
from app.utils.formatting import format_date, format_money
from app.utils.logging import get_logger
from app.utils.time import today_local
from app.utils.validation import first_validation_message

logger = get_logger(__name__)

STATUS_CSS = {
    "Pendiente": "kz-status-pending",
    "Por vencer": "kz-status-soon",
    "Vencido": "kz-status-overdue",
    "Pagado": "kz-status-paid",
    "Omitido": "kz-status-pending",
}


def _optional_amount(value: object) -> Decimal | None:
    if value is None or value == "":
        return None
    try:
        parsed = Decimal(str(value)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("El monto no es válido.") from exc
    return parsed


def _status_pill(label: str) -> None:
    ui.label(label).classes(f"kz-status-pill {STATUS_CSS.get(label, 'kz-status-pending')}")


@authenticated_page(path="/reminders", title="Recordatorios", active="reminders")
def reminders_page(user: UserDTO) -> None:
    actions = page_header(
        eyebrow="Compromisos",
        title="Recordatorios",
        subtitle=(
            "Organiza pagos próximos, controla vencimientos y convierte un compromiso "
            "pagado en un gasto real de tu historial."
        ),
    )

    try:
        with get_database().session() as session:
            categories = [
                category
                for category in CategoryService(session).list(user.id)
                if category.kind.value == "expense"
            ]
    except SQLAlchemyError:
        logger.exception("No fue posible cargar categorías para recordatorios")
        categories = []

    category_options = {0: "Sin categoría", **{category.id: category.name for category in categories}}

    with actions:
        ui.button("Nuevo recordatorio", icon="add", on_click=lambda: open_create()).props(
            "unelevated no-caps"
        )

    state: dict[str, int | None] = {
        "editing_id": None,
        "deleting_id": None,
        "paying_id": None,
    }

    # ------------------------------------------------------ crear / editar
    with ui.dialog() as edit_dialog, ui.card().classes("kz-dialog-card"):
        dialog_title = ui.label("Nuevo recordatorio").classes("kz-dialog-title")
        ui.label(
            "El monto es opcional. Si no lo defines ahora, se solicitará al marcar el pago."
        ).classes("kz-dialog-caption").style("white-space: normal")
        with ui.element("div").classes("kz-form-grid").style("margin-top: 6px"):
            title_input = (
                ui.input("Título", placeholder="Ej. Factura del agua")
                .props("outlined dense maxlength=120")
                .classes("kz-field w-full")
            )
            amount_input = (
                ui.number("Monto estimado (opcional)", min=0.01, step=0.01, precision=2, prefix="$")
                .props("outlined dense inputmode=decimal")
                .classes("kz-field w-full")
            )
            start_input = (
                ui.input("Fecha de inicio (opcional)")
                .props("outlined dense type=date")
                .classes("kz-field w-full")
            )
            due_input = (
                ui.input("Fecha límite", value=today_local().isoformat())
                .props("outlined dense type=date")
                .classes("kz-field w-full")
            )
        category_select = (
            ui.select(category_options, label="Categoría del gasto", value=0)
            .props("outlined dense options-dense")
            .classes("kz-field w-full")
        )
        description_input = (
            ui.textarea("Descripción opcional", placeholder="Detalle o número de referencia")
            .props("outlined dense autogrow input-style=min-height:72px maxlength=500")
            .classes("kz-field w-full")
        )
        dialog_error = error_label()

        def save_reminder() -> None:
            clear_error(dialog_error)
            try:
                payload = ReminderCreate(
                    title=title_input.value or "",
                    description=description_input.value or None,
                    amount=_optional_amount(amount_input.value),
                    start_date=start_input.value or None,
                    due_date=due_input.value or "",
                    category_id=int(category_select.value or 0) or None,
                )
            except (ValueError, PydanticValidationError) as exc:
                if isinstance(exc, PydanticValidationError):
                    show_error(dialog_error, first_validation_message(exc))
                else:
                    show_error(dialog_error, str(exc))
                return

            editing_id = state["editing_id"]
            try:
                with get_database().session() as session:
                    service = ReminderService(session)
                    if editing_id is None:
                        service.create(user.id, payload)
                    else:
                        service.update(user.id, int(editing_id), ReminderUpdate(**payload.model_dump()))
            except (ConflictError, NotFoundError) as exc:
                show_error(dialog_error, exc.message)
                return
            except SQLAlchemyError:
                logger.exception("Error de MySQL al guardar un recordatorio")
                show_error(dialog_error, "No se pudo guardar el recordatorio. Intenta nuevamente.")
                return

            edit_dialog.close()
            reminders_body.refresh()
            ui.notify(
                "Recordatorio actualizado." if editing_id is not None else "Recordatorio creado.",
                type="positive",
            )

        with ui.row().classes("kz-form-actions"):
            ui.button("Cancelar", on_click=edit_dialog.close).props("flat no-caps color=grey-8")
            ui.button("Guardar recordatorio", on_click=save_reminder).props("unelevated no-caps")

    def open_create() -> None:
        clear_error(dialog_error)
        state["editing_id"] = None
        dialog_title.text = "Nuevo recordatorio"
        title_input.value = ""
        amount_input.value = None
        start_input.value = ""
        due_input.value = today_local().isoformat()
        category_select.value = 0
        description_input.value = ""
        edit_dialog.open()

    def open_edit(reminder: ReminderDTO) -> None:
        clear_error(dialog_error)
        if reminder.status is not ReminderStatus.PENDING:
            ui.notify("Solo puedes editar recordatorios pendientes.", type="warning")
            return
        state["editing_id"] = reminder.id
        dialog_title.text = "Editar recordatorio"
        title_input.value = reminder.title
        amount_input.value = float(reminder.amount) if reminder.amount is not None else None
        start_input.value = reminder.start_date.isoformat() if reminder.start_date else ""
        due_input.value = reminder.due_date.isoformat()
        category_select.value = reminder.category_id or 0
        description_input.value = reminder.description or ""
        edit_dialog.open()

    # --------------------------------------------------------- marcar pagado
    with ui.dialog() as payment_dialog, ui.card().classes("kz-dialog-card"):
        ui.label("Registrar pago").classes("kz-dialog-title")
        payment_caption = ui.label("").classes("kz-dialog-caption").style(
            "white-space: normal"
        )
        with ui.element("div").classes("kz-form-grid").style("margin-top: 6px"):
            payment_amount = (
                ui.number("Monto pagado", min=0.01, step=0.01, precision=2, prefix="$")
                .props("outlined dense inputmode=decimal")
                .classes("kz-field w-full")
            )
            payment_date = (
                ui.input("Fecha del gasto", value=today_local().isoformat())
                .props("outlined dense type=date")
                .classes("kz-field w-full")
            )
        payment_category = (
            ui.select(category_options, label="Categoría del gasto", value=0)
            .props("outlined dense options-dense")
            .classes("kz-field w-full")
        )
        payment_error = error_label()

        def confirm_payment() -> None:
            clear_error(payment_error)
            if payment_amount.value is None:
                show_error(payment_error, "Ingresa el monto real pagado.")
                return
            try:
                payload = ReminderPayment(
                    amount=Decimal(str(payment_amount.value)),
                    occurred_on=payment_date.value or "",
                    category_id=int(payment_category.value or 0) or None,
                )
            except (InvalidOperation, ValueError, PydanticValidationError) as exc:
                if isinstance(exc, PydanticValidationError):
                    show_error(payment_error, first_validation_message(exc))
                else:
                    show_error(payment_error, "Revisa el monto y la fecha del pago.")
                return

            try:
                with get_database().session() as session:
                    ReminderService(session).mark_paid(
                        user.id, int(state["paying_id"] or 0), payload
                    )
            except (ConflictError, NotFoundError) as exc:
                show_error(payment_error, exc.message)
                return
            except SQLAlchemyError:
                logger.exception("Error de MySQL al marcar un recordatorio como pagado")
                show_error(payment_error, "No se pudo registrar el pago. Intenta nuevamente.")
                return

            payment_dialog.close()
            reminders_body.refresh()
            ui.notify("Pago registrado en tu historial de gastos.", type="positive")

        with ui.row().classes("kz-form-actions"):
            ui.button("Cancelar", on_click=payment_dialog.close).props("flat no-caps color=grey-8")
            ui.button("Registrar gasto", on_click=confirm_payment).props("unelevated no-caps")

    def open_payment(reminder: ReminderDTO) -> None:
        clear_error(payment_error)
        state["paying_id"] = reminder.id
        payment_caption.text = (
            f"«{reminder.title}» venció o vence el {format_date(reminder.due_date)}. "
            "Al confirmar se creará un gasto en tu historial."
        )
        payment_amount.value = float(reminder.amount) if reminder.amount is not None else None
        payment_date.value = today_local().isoformat()
        payment_category.value = reminder.category_id or 0
        payment_dialog.open()

    # ------------------------------------------------------------- eliminar
    with ui.dialog() as delete_dialog, ui.card().classes("kz-dialog-card"):
        ui.label("Eliminar recordatorio").classes("kz-dialog-title")
        delete_message = ui.label("").classes("kz-dialog-caption").style("white-space: normal")
        ui.label(
            "Si ya estaba pagado, el gasto asociado se conserva en el historial."
        ).classes("kz-help").style("margin-top: 8px")
        with ui.row().classes("w-full justify-end gap-2").style("margin-top: 22px"):
            ui.button("Cancelar", on_click=delete_dialog.close).props("flat no-caps color=grey-8")
            ui.button(
                "Eliminar",
                on_click=lambda: (
                    delete_dialog.close(),
                    delete_reminder(int(state["deleting_id"] or 0)),
                ),
            ).props("unelevated no-caps color=negative")

    def open_delete(reminder: ReminderDTO) -> None:
        state["deleting_id"] = reminder.id
        delete_message.text = (
            f"¿Eliminar «{reminder.title}»? Esta acción no se puede deshacer."
        )
        delete_dialog.open()

    def delete_reminder(reminder_id: int) -> None:
        try:
            with get_database().session() as session:
                ReminderService(session).delete(user.id, reminder_id)
        except NotFoundError as exc:
            ui.notify(exc.message, type="negative")
            return
        except SQLAlchemyError:
            logger.exception("Error de MySQL al eliminar un recordatorio")
            ui.notify("No se pudo eliminar el recordatorio. Intenta nuevamente.", type="negative")
            return
        reminders_body.refresh()
        ui.notify("Recordatorio eliminado.", type="positive")

    # --------------------------------------------------------------- listado
    @ui.refreshable
    def reminders_body() -> None:
        try:
            with get_database().session() as session:
                reminders = ReminderService(session).list(user.id)
        except SQLAlchemyError:
            logger.exception("No fue posible listar recordatorios del usuario %s", user.id)
            with ui.element("div").classes("kz-card kz-card-pad w-full"):
                empty_state(
                    icon="cloud_off",
                    title="No se pudieron cargar los recordatorios",
                    message="Verifica la conexión con MySQL y recarga la página.",
                )
            return

        if not reminders:
            with ui.element("div").classes("kz-card w-full"):
                empty_state(
                    icon="notifications_none",
                    title="Todavía no tienes recordatorios",
                    message=(
                        "Crea un compromiso con fecha límite. Cuando lo pagues, Kaizen "
                        "registrará el gasto automáticamente."
                    ),
                    action_label="Crear recordatorio",
                    on_action=open_create,
                )
            return

        pending = [item for item in reminders if item.status is ReminderStatus.PENDING]
        completed = [item for item in reminders if item.status is not ReminderStatus.PENDING]
        overdue = [item for item in pending if item.is_overdue]
        soon = [item for item in pending if item.status_label == "Por vencer"]

        with ui.element("div").classes("kz-summary-strip w-full"):
            for label, value in (
                ("Pendientes", len(pending)),
                ("Vencidos", len(overdue)),
                ("Por vencer (7 días)", len(soon)),
                ("Pagados / omitidos", len(completed)),
            ):
                with ui.element("div").classes("kz-summary-item"):
                    ui.label(label).classes("kz-summary-label")
                    ui.label(str(value)).classes("kz-summary-value")

        def render_row(reminder: ReminderDTO) -> None:
            with ui.element("div").classes("kz-reminder-row"):
                with ui.element("div").classes("kz-reminder-main"):
                    ui.label(reminder.title).classes("kz-reminder-title")
                    details = reminder.description or "Sin descripción"
                    if reminder.category_name:
                        details = f"{reminder.category_name} · {details}"
                    ui.label(details).classes("kz-reminder-desc")
                date_text = f"Vence: {format_date(reminder.due_date)}"
                if reminder.start_date:
                    date_text = f"Inicio: {format_date(reminder.start_date)} · {date_text}"
                ui.label(date_text).classes("kz-reminder-dates")
                ui.label(
                    format_money(reminder.amount) if reminder.amount is not None else "Sin monto"
                ).classes("kz-reminder-amount")
                with ui.element("div").classes("kz-reminder-status"):
                    _status_pill(reminder.status_label)
                with ui.element("div").classes("kz-reminder-actions"):
                    if reminder.status is ReminderStatus.PENDING:
                        ui.button(icon="task_alt", on_click=lambda r=reminder: open_payment(r)).props(
                            "flat round dense size=sm aria-label='Marcar como pagado'"
                        ).tooltip("Marcar como pagado")
                        ui.button(icon="edit", on_click=lambda r=reminder: open_edit(r)).props(
                            "flat round dense size=sm aria-label='Editar recordatorio'"
                        ).tooltip("Editar")
                    else:
                        if reminder.transaction_id is not None:
                            ui.button(icon="receipt_long").props(
                                "flat round dense size=sm aria-label='Gasto generado'"
                            ).tooltip(f"Gasto #{reminder.transaction_id}")
                    ui.button(
                        icon="delete_outline",
                        on_click=lambda r=reminder: open_delete(r),
                    ).props(
                        "flat round dense size=sm aria-label='Eliminar recordatorio'"
                    ).tooltip("Eliminar")

        with ui.element("div").classes("kz-card kz-card-pad w-full"):
            with ui.element("div").classes("kz-card-head"):
                with ui.element("div"):
                    ui.label("Pendientes").classes("kz-card-title")
                    ui.label(
                        "Ordenados por fecha límite. Los vencidos se resaltan."
                    ).classes("kz-card-caption")
                ui.label(f"{len(pending)}").classes("kz-badge kz-badge-neutral")
            if not pending:
                empty_state(
                    icon="check_circle",
                    title="No tienes compromisos pendientes",
                    message="Todos tus recordatorios están pagados u omitidos.",
                )
            else:
                with ui.element("div").classes("kz-reminder-head"):
                    ui.label("Compromiso")
                    ui.label("Fechas")
                    ui.label("Monto").style("text-align:right")
                    ui.label("Estado")
                    ui.label("Acciones").style("text-align:right")
                for reminder in pending:
                    render_row(reminder)

        if completed:
            with ui.element("div").classes("kz-card kz-card-pad w-full"):
                with ui.element("div").classes("kz-card-head"):
                    with ui.element("div"):
                        ui.label("Pagados y omitidos").classes("kz-card-title")
                        ui.label(
                            "Conservan el vínculo con el gasto generado en el historial."
                        ).classes("kz-card-caption")
                    ui.label(f"{len(completed)}").classes("kz-badge kz-badge-neutral")
                with ui.element("div").classes("kz-reminder-head"):
                    ui.label("Compromiso")
                    ui.label("Fechas")
                    ui.label("Monto").style("text-align:right")
                    ui.label("Estado")
                    ui.label("Acciones").style("text-align:right")
                for reminder in completed:
                    render_row(reminder)

    reminders_body()


__all__ = ["reminders_page"]
