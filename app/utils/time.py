"""Utilidades de fecha y hora.

MySQL DATETIME no conserva la zona horaria. Kaizen almacena siempre UTC de
forma ingenua (sin tzinfo) y presenta las fechas según la zona configurada.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

SPANISH_MONTHS = (
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
)
SPANISH_MONTHS_SHORT = (
    "ene",
    "feb",
    "mar",
    "abr",
    "may",
    "jun",
    "jul",
    "ago",
    "sep",
    "oct",
    "nov",
    "dic",
)


def utc_now() -> datetime:
    """Fecha y hora UTC sin tzinfo, compatible con MySQL DATETIME."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def today_local() -> date:
    """Fecha actual del servidor.

    La fecha de negocio se maneja como fecha civil. Para una instalación
    multi-zona se debería parametrizar por usuario; no es un requisito de esta
    primera fase.
    """
    return date.today()


def first_day_of_month(value: date) -> date:
    return value.replace(day=1)


def last_day_of_month(value: date) -> date:
    if value.month == 12:
        next_month = value.replace(year=value.year + 1, month=1, day=1)
    else:
        next_month = value.replace(month=value.month + 1, day=1)
    return next_month - timedelta(days=1)


def month_start(value: date, offset_months: int = 0) -> date:
    """Primer día del mes desplazado ``offset_months`` respecto de ``value``."""
    month_index = value.year * 12 + (value.month - 1) + offset_months
    year, month_zero_based = divmod(month_index, 12)
    return date(year, month_zero_based + 1, 1)


def format_date_es(value: date) -> str:
    return f"{value.day:02d} {SPANISH_MONTHS_SHORT[value.month - 1]} {value.year}"


def format_date_iso(value: date) -> str:
    return value.isoformat()


__all__ = [
    "SPANISH_MONTHS",
    "SPANISH_MONTHS_SHORT",
    "first_day_of_month",
    "format_date_es",
    "format_date_iso",
    "last_day_of_month",
    "month_start",
    "today_local",
    "utc_now",
]
