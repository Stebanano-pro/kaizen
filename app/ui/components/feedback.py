"""Mensajes de error, confirmaciones y estados de fallo."""

from __future__ import annotations

from typing import Callable

from nicegui import ui

from app.ui.components.cards import empty_state


def error_label() -> ui.label:
    """Etiqueta de error accesible, oculta cuando está vacía por CSS."""
    return ui.label("").classes("kz-form-error").props("role=alert")


def success_label() -> ui.label:
    return ui.label("").classes("kz-banner-success").props("role=status")


def show_error(label: ui.label, message: str) -> None:
    label.text = message


def clear_error(label: ui.label) -> None:
    label.text = ""


def confirm_delete_dialog(
    *,
    title: str,
    message: str,
    on_confirm: Callable[[], None],
    confirm_text: str = "Eliminar",
) -> ui.dialog:
    """Diálogo de confirmación con acción destructiva explícita."""
    with ui.dialog() as dialog, ui.card().classes("kz-dialog-card"):
        ui.label(title).classes("kz-dialog-title")
        ui.label(message).classes("kz-dialog-caption").style("white-space: normal")
        with ui.row().classes("w-full justify-end gap-2").style("margin-top: 22px"):
            ui.button("Cancelar", on_click=dialog.close).props("flat no-caps color=grey-8")
            ui.button(confirm_text, on_click=lambda: _confirm(dialog, on_confirm)).props(
                "unelevated no-caps color=negative"
            )
    return dialog


def _confirm(dialog: ui.dialog, on_confirm: Callable[[], None]) -> None:
    dialog.close()
    on_confirm()


def database_error_screen() -> None:
    """Pantalla segura cuando MySQL no está disponible; no expone la DSN."""
    with ui.element("div").classes("kz-error-page"):
        with ui.element("div").classes("kz-card kz-error-card"):
            with ui.element("div").classes("kz-placeholder-icon"):
                ui.icon("dns")
            ui.label("No se pudo conectar con MySQL").classes("kz-error-title")
            ui.label(
                "Kaizen necesita la base de datos configurada para iniciar sesión. "
                "Verifica que el servidor MySQL esté activo y que KAIZEN_DATABASE_URL "
                "sea correcta. Los detalles técnicos quedaron en el archivo de logs."
            ).classes("kz-placeholder-text").style("margin-left:auto;margin-right:auto")
            ui.label(
                "Consulta la sección «Solución de problemas» del README para más ayuda."
            ).classes("kz-help").style("margin-top:16px")


def generic_error_screen() -> None:
    with ui.element("div").classes("kz-error-page"):
        with ui.element("div").classes("kz-card kz-error-card"):
            with ui.element("div").classes("kz-placeholder-icon"):
                ui.icon("error_outline")
            ui.label("Ocurrió un problema inesperado").classes("kz-error-title")
            ui.label(
                "La operación no se pudo completar. Intenta nuevamente; si el problema "
                "continúa, revisa los logs del servidor."
            ).classes("kz-placeholder-text").style("margin-left:auto;margin-right:auto")


def placeholder_panel(
    *,
    icon: str,
    title: str,
    description: str,
    planned_items: list[str],
    note: str | None = None,
) -> None:
    with ui.element("div").classes("kz-card kz-placeholder"):
        with ui.element("div").classes("kz-placeholder-icon"):
            ui.icon(icon)
        from app.ui.components.cards import planned_badge

        planned_badge("Módulo en preparación")
        ui.label(title).classes("kz-placeholder-title")
        ui.label(description).classes("kz-placeholder-text")
        if planned_items:
            with ui.element("div").classes("kz-placeholder-list"):
                for item in planned_items:
                    with ui.element("div").classes("kz-placeholder-item"):
                        ui.icon("check")
                        ui.label(item)
        if note:
            ui.label(note).classes("kz-help").style("margin-top:18px")


def not_found_screen() -> None:
    with ui.element("div").classes("kz-error-page"):
        with ui.element("div").classes("kz-card kz-error-card"):
            empty_state(
                icon="search_off",
                title="Página no encontrada",
                message="La dirección que abriste no existe en Kaizen.",
                action_label="Volver al dashboard",
                on_action=lambda: ui.navigate.to("/dashboard"),
            )


__all__ = [
    "clear_error",
    "confirm_delete_dialog",
    "database_error_screen",
    "error_label",
    "generic_error_screen",
    "not_found_screen",
    "placeholder_panel",
    "show_error",
    "success_label",
]
