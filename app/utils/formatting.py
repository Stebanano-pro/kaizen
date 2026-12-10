"""Formato de valores financieros y de presentación."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from app.utils.time import SPANISH_MONTHS, format_date_es

CENT = Decimal("0.01")


def to_decimal(value: object, *, default: Decimal | None = None) -> Decimal:
    """Convierte de forma segura a Decimal con dos decimales."""
    if value is None:
        if default is not None:
            return default
        raise ValueError("El valor monetario es obligatorio.")
    try:
        return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("El valor monetario no es válido.") from exc


def format_money(
    amount: Decimal | int | float | str | None,
    *,
    currency: str = "COP",
    show_cents_when_zero: bool = False,
) -> str:
    """Formatea dinero sin depender del locale del sistema.

    Ejemplos: ``$ 1.250.000`` y ``-$ 45.900,50``.
    """
    if amount is None:
        amount = Decimal("0")
    try:
        value = Decimal(str(amount)).quantize(CENT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        value = Decimal("0")

    negative = value < 0
    absolute = abs(value)
    integer_part, decimal_part = f"{absolute:.2f}".split(".")
    grouped = f"{int(integer_part):,}".replace(",", ".")
    prefix = "-" if negative else ""
    symbol = "$" if currency.upper() in {"COP", "USD", "EUR", "MXN", "ARS", "CLP"} else ""
    separator = " " if symbol else ""

    if decimal_part == "00" and currency.upper() == "COP" and not show_cents_when_zero:
        return f"{prefix}{symbol}{separator}{grouped}"
    return f"{prefix}{symbol}{separator}{grouped},{decimal_part}"


def format_date(value) -> str:
    return format_date_es(value)


def format_period(start, end) -> str:
    if start == end:
        return format_date_es(start)
    if start.year == end.year and start.month == end.month:
        return (
            f"{start.day:02d} – {end.day:02d} "
            f"{SPANISH_MONTHS[start.month - 1]} {start.year}"
        )
    if start.year == end.year:
        return (
            f"{start.day:02d} {SPANISH_MONTHS[start.month - 1]} – "
            f"{end.day:02d} {SPANISH_MONTHS[end.month - 1]} {end.year}"
        )
    return f"{format_date_es(start)} – {format_date_es(end)}"


def initials(full_name: str) -> str:
    parts = [part for part in full_name.strip().split() if part]
    if not parts:
        return "K"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def first_name(full_name: str) -> str:
    parts = [part for part in full_name.strip().split() if part]
    return parts[0] if parts else "usuario"


__all__ = [
    "first_name",
    "format_date",
    "format_money",
    "format_period",
    "initials",
    "to_decimal",
]
