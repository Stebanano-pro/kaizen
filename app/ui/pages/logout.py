"""Cierre de sesión por navegación directa a /logout."""

from __future__ import annotations

from nicegui import ui

from app.core.auth import clear_session
from app.ui.theme import apply_theme


@ui.page("/logout", title="Sesión cerrada · Kaizen")
def logout_page() -> None:
    apply_theme()
    clear_session()
    ui.navigate.to("/login")


__all__ = ["logout_page"]
