"""Estructura visual común: encabezado, navegación lateral y cierre de sesión."""

from __future__ import annotations

from nicegui import ui

from app.core.auth import clear_session
from app.legal import PRIVACY_POLICY_PATH
from app.services.dto import UserDTO
from app.ui.theme import apply_theme
from app.utils.formatting import format_date, initials
from app.utils.time import today_local

NAV_ITEMS: tuple[tuple[str, str, str, str, str | None], ...] = (
    ("dashboard", "Dashboard", "space_dashboard", "/dashboard", None),
    ("transactions", "Transacciones", "swap_vert", "/transactions", None),
    ("categories", "Categorías", "category", "/categories", None),
    ("savings", "Metas de ahorro", "savings", "/savings-goals", "Futuro"),
    ("reminders", "Recordatorios", "notifications_none", "/reminders", None),
    ("reports", "Reportes", "bar_chart", "/reports", None),
)


def _go(path: str) -> None:
    ui.navigate.to(path)


def logout() -> None:
    clear_session()
    ui.notify("Tu sesión se cerró correctamente.", type="positive")
    ui.navigate.to("/login")


def _nav_item(
    *,
    key: str,
    label: str,
    icon: str,
    path: str,
    active: str,
    badge: str | None = None,
) -> None:
    classes = "kz-nav-item active" if key == active else "kz-nav-item"
    with ui.element("div").classes(classes).on("click", lambda _=None, p=path: _go(p)):
        ui.icon(icon)
        ui.label(label)
        if badge:
            ui.label(badge).classes("kz-nav-badge")


def render_shell(user: UserDTO, *, active: str, page_title: str) -> ui.column:
    """Construye el layout privado y devuelve el contenedor de contenido."""
    apply_theme()

    drawer = (
        ui.left_drawer(value=True, bordered=False)
        .classes("kz-drawer")
        .props("width=272 :breakpoint=1100 show-if-above")
    )
    with drawer:
        with ui.element("div").classes("kz-brand"):
            with ui.element("div").classes("kz-logo"):
                ui.label("K")
            with ui.element("div"):
                ui.label("Kaizen").classes("kz-brand-name")
                ui.label("Finanzas personales").classes("kz-brand-tag")

        ui.label("Espacio personal").classes("kz-nav-section")
        for key, label, icon, path, badge in NAV_ITEMS:
            _nav_item(
                key=key,
                label=label,
                icon=icon,
                path=path,
                active=active,
                badge=badge,
            )

        with ui.element("div").classes("kz-drawer-footer"):
            ui.label("Cuenta").classes("kz-nav-section")
            with ui.element("div").classes("kz-nav-item").on(
                "click", lambda _=None: _go("/profile")
            ):
                ui.icon("person_outline")
                ui.label("Perfil")
            with ui.element("div").classes("kz-nav-item").on(
                "click", lambda _=None: _go(PRIVACY_POLICY_PATH)
            ):
                ui.icon("privacy_tip")
                ui.label("Tratamiento de datos")
            with ui.element("div").classes("kz-drawer-user").style("margin-top: 14px"):
                ui.label(initials(user.full_name)).classes("kz-avatar small")
                with ui.element("div"):
                    ui.label(user.full_name).classes("kz-drawer-user-name")
                    ui.label(user.email).classes("kz-drawer-user-email")
            ui.label(
                "Los datos financieros se guardan en la base MySQL de Kaizen."
            ).classes("kz-drawer-note")

    with ui.header(elevated=False, bordered=False).classes("kz-header"):
        with ui.row().classes("kz-header-inner no-wrap"):
            ui.button(icon="menu", on_click=drawer.toggle).props(
                "flat round dense aria-label='Abrir menú de navegación'"
            ).classes("kz-menu-button")
            with ui.element("div").classes("column").style("gap: 0"):
                ui.label(page_title).classes("kz-header-title")
                ui.label("Kaizen · Finanzas personales").classes("kz-header-subtitle")
            ui.space()
            ui.label(format_date(today_local())).classes(
                "kz-header-subtitle kz-header-date"
            ).style("margin-right: 12px")
            with ui.element("div").classes("kz-header-user").on(
                "click", lambda _=None: _go("/profile")
            ).style("cursor: pointer"):
                ui.label(initials(user.full_name)).classes("kz-avatar")
                with ui.element("div").classes("column").style("gap: 0"):
                    ui.label(user.full_name).classes("kz-header-user-name")
                    ui.label("Cuenta personal").classes("kz-header-user-role")
            ui.button(icon="logout", on_click=logout).props(
                "flat round dense color=grey-8 aria-label='Cerrar sesión'"
            ).tooltip("Cerrar sesión")

    content = ui.column().classes("kz-content")
    return content


__all__ = ["NAV_ITEMS", "logout", "render_shell"]
