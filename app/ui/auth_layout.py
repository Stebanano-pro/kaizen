"""Estructura compartida de las páginas públicas de autenticación."""

from __future__ import annotations

from nicegui import ui

from app.legal import PRIVACY_POLICY_PATH
from app.ui.theme import apply_theme


def render_auth_shell(
    *,
    title: str,
    subtitle: str,
) -> ui.column:
    """Dibuja el panel de marca y devuelve el contenedor del formulario."""
    apply_theme()

    with ui.element("div").classes("kz-auth"):
        with ui.element("aside").classes("kz-auth-brand"):
            with ui.element("div"):
                with ui.row().classes("items-center gap-3 no-wrap"):
                    with ui.element("div").classes("kz-logo"):
                        ui.label("K")
                    with ui.element("div"):
                        ui.label("Kaizen").classes("kz-auth-brand-name")
                        ui.label("Finanzas personales").classes("kz-auth-brand-tag")

            with ui.element("div"):
                ui.label("Cada peso cuenta.").classes("kz-auth-headline")
                ui.label("Cada decisión, más clara.").classes("kz-auth-headline").style(
                    "color: #E8D6A6"
                )
                ui.label(
                    "Un espacio sobrio para registrar tus ingresos y gastos, "
                    "entender tus hábitos y avanzar con intención."
                ).classes("kz-auth-copy")
                with ui.element("div").classes("kz-auth-features"):
                    for icon, text in (
                        ("lock", "Datos privados en una base MySQL propia"),
                        ("category", "Categorías adaptadas a tu forma de vivir"),
                        ("insights", "Historial y balance por periodos"),
                    ):
                        with ui.element("div").classes("kz-auth-feature"):
                            with ui.element("div").classes("kz-auth-feature-icon"):
                                ui.icon(icon)
                            ui.label(text)

            ui.label(
                "Kaizen · Proyecto académico de Seminario de Grado · Universidad ECCI\n"
                "Sin sincronización bancaria ni procesamiento de pagos."
            ).classes("kz-auth-footnote").style("white-space: pre-line")

        with ui.element("main").classes("kz-auth-panel"):
            with ui.element("div").classes("kz-auth-card"):
                with ui.element("div").classes("kz-auth-mobile-brand"):
                    with ui.element("div").classes("kz-logo"):
                        ui.label("K")
                    with ui.element("div"):
                        ui.label("Kaizen").classes("kz-brand-name")
                        ui.label("Finanzas personales").classes("kz-brand-tag")
                ui.label(title).classes("kz-auth-title")
                ui.label(subtitle).classes("kz-auth-subtitle")
                form = ui.column().classes("kz-auth-form")
                with ui.element("div").classes("kz-auth-policy"):
                    ui.link(
                        "Términos y política de tratamiento de datos personales",
                        PRIVACY_POLICY_PATH,
                    ).classes("kz-auth-link")
                    ui.label(
                        "Tratamiento conforme a la Ley 1581 de 2012 de Colombia."
                    ).classes("kz-auth-policy-note")
    return form


__all__ = ["render_auth_shell"]
