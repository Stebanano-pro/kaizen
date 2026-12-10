"""Gestión de categorías personalizables."""

from __future__ import annotations

from nicegui import ui
from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.core.exceptions import ConflictError, NotFoundError
from app.database.connection import get_database
from app.database.models.enums import TransactionType
from app.schemas.user import CategoryCreate
from app.services.category_service import CategoryService
from app.services.dto import CategoryDTO, UserDTO
from app.ui.components.cards import empty_state, kind_badge, page_header
from app.ui.components.feedback import clear_error, error_label, show_error
from app.ui.page import authenticated_page
from app.utils.logging import get_logger
from app.utils.validation import first_validation_message

logger = get_logger(__name__)


@authenticated_page(path="/categories", title="Categorías", active="categories")
def categories_page(user: UserDTO) -> None:
    actions = page_header(
        eyebrow="Organización",
        title="Categorías",
        subtitle=(
            "Clasifica tus ingresos y gastos. Cada categoría pertenece solo a tu cuenta "
            "y puede editarse sin afectar la información de otros usuarios."
        ),
    )
    with actions:
        ui.button(
            "Nueva categoría",
            icon="add",
            on_click=lambda: open_edit(None),
        ).props("unelevated no-caps")

    state: dict[str, int | None] = {"editing_id": None, "deleting_id": None}

    with ui.dialog() as edit_dialog, ui.card().classes("kz-dialog-card"):
        dialog_title = ui.label("Nueva categoría").classes("kz-dialog-title")
        ui.label(
            "El tipo determina si los movimientos asociados suman como ingreso o gasto."
        ).classes("kz-dialog-caption").style("white-space: normal")
        name_input = (
            ui.input("Nombre", placeholder="Ej. Mascotas, Arriendo, Freelance")
            .props("outlined dense autofocus")
            .classes("kz-field w-full")
        )
        kind_select = (
            ui.select(
                {TransactionType.EXPENSE.value: "Gasto", TransactionType.INCOME.value: "Ingreso"},
                label="Tipo",
                value=TransactionType.EXPENSE.value,
            )
            .props("outlined dense options-dense")
            .classes("kz-field w-full")
        )
        description_input = (
            ui.textarea("Descripción opcional", placeholder="Una nota breve para recordar su uso")
            .props("outlined dense autogrow input-style=min-height:72px")
            .classes("kz-field w-full")
        )
        dialog_error = error_label()

        def save_category() -> None:
            clear_error(dialog_error)
            try:
                kind = TransactionType(str(kind_select.value))
                payload = CategoryCreate(
                    name=name_input.value or "",
                    kind=kind,
                    description=description_input.value or None,
                )
            except (ValueError, PydanticValidationError) as exc:
                if isinstance(exc, PydanticValidationError):
                    show_error(dialog_error, first_validation_message(exc))
                else:
                    show_error(dialog_error, "Selecciona un tipo de categoría válido.")
                return

            editing_id = state["editing_id"]
            try:
                with get_database().session() as session:
                    service = CategoryService(session)
                    if editing_id is None:
                        service.create(user.id, payload)
                    else:
                        service.update(user.id, int(editing_id), payload)
            except (ConflictError, NotFoundError) as exc:
                show_error(dialog_error, exc.message)
                return
            except SQLAlchemyError:
                logger.exception("Error de MySQL al guardar una categoría")
                show_error(dialog_error, "No se pudo guardar la categoría. Intenta nuevamente.")
                return

            edit_dialog.close()
            categories_body.refresh()
            ui.notify(
                "Categoría actualizada." if editing_id is not None else "Categoría creada.",
                type="positive",
            )

        with ui.row().classes("kz-form-actions"):
            ui.button("Cancelar", on_click=edit_dialog.close).props("flat no-caps color=grey-8")
            ui.button("Guardar categoría", on_click=save_category).props("unelevated no-caps")

    delete_state: dict[str, int | None] = {"category_id": None}

    def delete_category(category_id: int) -> None:
        try:
            with get_database().session() as session:
                CategoryService(session).delete(user.id, category_id)
        except (ConflictError, NotFoundError) as exc:
            ui.notify(exc.message, type="negative", multi_line=True)
            return
        except SQLAlchemyError:
            logger.exception("Error de MySQL al eliminar una categoría")
            ui.notify("No se pudo eliminar la categoría. Intenta nuevamente.", type="negative")
            return
        categories_body.refresh()
        ui.notify("Categoría eliminada.", type="positive")

    with ui.dialog() as delete_dialog, ui.card().classes("kz-dialog-card"):
        ui.label("Eliminar categoría").classes("kz-dialog-title")
        delete_message = ui.label("").classes("kz-dialog-caption").style("white-space: normal")
        with ui.row().classes("w-full justify-end gap-2").style("margin-top: 22px"):
            ui.button("Cancelar", on_click=delete_dialog.close).props("flat no-caps color=grey-8")
            ui.button(
                "Eliminar",
                on_click=lambda: (
                    delete_dialog.close(),
                    delete_category(int(delete_state["category_id"] or 0)),
                ),
            ).props("unelevated no-caps color=negative")

    def open_edit(category: CategoryDTO | None) -> None:
        clear_error(dialog_error)
        if category is None:
            state["editing_id"] = None
            dialog_title.text = "Nueva categoría"
            name_input.value = ""
            kind_select.value = TransactionType.EXPENSE.value
            description_input.value = ""
        else:
            state["editing_id"] = category.id
            dialog_title.text = "Editar categoría"
            name_input.value = category.name
            kind_select.value = category.kind.value
            description_input.value = category.description or ""
        edit_dialog.open()

    def open_delete(category: CategoryDTO) -> None:
        delete_state["category_id"] = category.id
        delete_message.text = (
            f"¿Eliminar «{category.name}»? Esta acción no se puede deshacer. "
            "Solo es posible si la categoría no tiene movimientos asociados."
        )
        delete_dialog.open()

    @ui.refreshable
    def categories_body() -> None:
        try:
            with get_database().session() as session:
                categories = CategoryService(session).list(user.id)
        except SQLAlchemyError:
            logger.exception("No fue posible listar categorías del usuario %s", user.id)
            with ui.element("div").classes("kz-card kz-card-pad w-full"):
                empty_state(
                    icon="cloud_off",
                    title="No se pudieron cargar las categorías",
                    message="Verifica la conexión con MySQL y recarga la página.",
                )
            return

        if not categories:
            with ui.element("div").classes("kz-card w-full"):
                empty_state(
                    icon="category",
                    title="Todavía no tienes categorías",
                    message=(
                        "Crea al menos una categoría de ingreso y una de gasto para "
                        "poder clasificar tus movimientos."
                    ),
                    action_label="Crear categoría",
                    on_action=lambda: open_edit(None),
                )
            return

        for kind, heading, description, icon in (
            (
                TransactionType.EXPENSE,
                "Categorías de gasto",
                "Agrupan el dinero que sale de tu cuenta.",
                "trending_down",
            ),
            (
                TransactionType.INCOME,
                "Categorías de ingreso",
                "Agrupan el dinero que entra a tu cuenta.",
                "trending_up",
            ),
        ):
            items = [category for category in categories if category.kind == kind]
            if not items:
                continue
            with ui.element("div").classes("kz-card kz-card-pad w-full"):
                with ui.element("div").classes("kz-card-head"):
                    with ui.row().classes("items-center gap-3 no-wrap"):
                        with ui.element("div").classes("kz-stat-icon"):
                            ui.icon(icon)
                        with ui.element("div"):
                            ui.label(heading).classes("kz-card-title")
                            ui.label(description).classes("kz-card-caption")
                    ui.label(f"{len(items)}").classes("kz-badge kz-badge-neutral")
                with ui.element("div").classes("kz-list-head kz-cat-head"):
                    ui.label("Categoría")
                    ui.label("Tipo")
                    ui.label("Uso")
                    ui.label("Acciones").style("text-align:right")
                for category in items:
                    with ui.element("div").classes("kz-cat-row"):
                        with ui.element("div").classes("kz-cat-name"):
                            ui.label(category.name).classes("kz-cat-name-main")
                            ui.label(category.description or "Sin descripción").classes(
                                "kz-cat-name-desc"
                            )
                        with ui.element("div").classes("kz-cat-kind"):
                            kind_badge(category.kind)
                        count_text = (
                            "1 movimiento"
                            if category.transaction_count == 1
                            else f"{category.transaction_count} movimientos"
                        )
                        ui.label(count_text).classes("kz-cat-count")
                        with ui.element("div").classes("kz-cat-actions"):
                            ui.button(
                                icon="edit",
                                on_click=lambda c=category: open_edit(c),
                            ).props("flat round dense size=sm aria-label='Editar categoría'").tooltip(
                                "Editar"
                            )
                            ui.button(
                                icon="delete_outline",
                                on_click=lambda c=category: open_delete(c),
                            ).props(
                                "flat round dense size=sm aria-label='Eliminar categoría'"
                            ).tooltip("Eliminar")

    categories_body()


__all__ = ["categories_page"]
