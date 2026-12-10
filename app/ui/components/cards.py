"""Componentes reutilizables de presentación."""

from __future__ import annotations

from typing import Callable

from nicegui import ui

from app.database.models.enums import TransactionType
from app.utils.formatting import format_money


def page_header(
    *,
    eyebrow: str,
    title: str,
    subtitle: str,
) -> ui.element:
    """Encabezado de página y contenedor para acciones alineadas a la derecha."""
    with ui.element("div").classes("kz-page-head"):
        with ui.element("div").classes("kz-page-head-main"):
            ui.label(eyebrow).classes("kz-eyebrow")
            ui.label(title).classes("kz-page-title")
            ui.label(subtitle).classes("kz-page-subtitle")
        with ui.row().classes("kz-page-actions") as actions:
            pass
    return actions


def stat_card(
    *,
    label: str,
    value: str,
    icon: str,
    hint: str,
    tone: str = "balance",
    value_class: str = "",
) -> None:
    with ui.element("div").classes(f"kz-card kz-stat kz-stat-{tone}"):
        with ui.element("div").classes("kz-stat-top"):
            ui.label(label).classes("kz-stat-label")
            with ui.element("div").classes("kz-stat-icon"):
                ui.icon(icon)
        ui.label(value).classes(f"kz-stat-value {value_class}".strip())
        ui.label(hint).classes("kz-stat-hint")


def kind_badge(kind: TransactionType) -> None:
    css = "kz-badge-income" if kind == TransactionType.INCOME else "kz-badge-expense"
    text = "Ingreso" if kind == TransactionType.INCOME else "Gasto"
    with ui.element("span").classes(f"kz-badge {css}"):
        ui.element("span").classes("kz-badge-dot")
        ui.label(text)


def neutral_badge(text: str) -> None:
    ui.label(text).classes("kz-badge kz-badge-neutral")


def planned_badge(text: str = "Planificado") -> None:
    ui.label(text).classes("kz-badge kz-badge-planned")


def empty_state(
    *,
    icon: str,
    title: str,
    message: str,
    action_label: str | None = None,
    on_action: Callable[[], None] | None = None,
) -> None:
    with ui.element("div").classes("kz-empty"):
        with ui.element("div").classes("kz-empty-icon"):
            ui.icon(icon)
        ui.label(title).classes("kz-empty-title")
        ui.label(message).classes("kz-empty-text")
        if action_label and on_action is not None:
            ui.button(action_label, on_click=on_action).props("unelevated no-caps").classes(
                "kz-empty-action"
            )


def info_row(label: str, value: str) -> None:
    with ui.element("div").classes("kz-info-row"):
        ui.label(label).classes("kz-info-label")
        ui.label(value).classes("kz-info-value")


def money_text(amount, *, currency: str = "COP") -> str:
    return format_money(amount, currency=currency)


__all__ = [
    "empty_state",
    "info_row",
    "kind_badge",
    "money_text",
    "neutral_badge",
    "page_header",
    "planned_badge",
    "stat_card",
]
