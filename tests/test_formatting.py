"""Formato de dinero, fechas y cálculo de periodos."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from app.utils.formatting import (
    first_name,
    format_money,
    format_period,
    initials,
    to_decimal,
)
from app.utils.periods import resolve_period
from app.utils.time import last_day_of_month, month_start


@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        (Decimal("1250000"), "$ 1.250.000"),
        (Decimal("1250000.00"), "$ 1.250.000"),
        (Decimal("45900.50"), "$ 45.900,50"),
        (Decimal("-45900.50"), "-$ 45.900,50"),
        (0, "$ 0"),
        (None, "$ 0"),
        ("no-es-un-numero", "$ 0"),
    ],
)
def test_format_money_cop(amount, expected: str) -> None:
    assert format_money(amount) == expected


def test_format_money_currency_and_cents_options() -> None:
    assert format_money(Decimal("1234.50"), currency="EUR") == "$ 1.234,50"
    assert format_money(Decimal("1234.50"), currency="GBP") == "1.234,50"
    assert (
        format_money(Decimal("1250000"), show_cents_when_zero=True)
        == "$ 1.250.000,00"
    )


def test_to_decimal_rounds_half_up_and_validates() -> None:
    assert to_decimal("25.005") == Decimal("25.01")
    assert to_decimal(25) == Decimal("25.00")
    assert to_decimal(None, default=Decimal("1.00")) == Decimal("1.00")
    with pytest.raises(ValueError):
        to_decimal(None)
    with pytest.raises(ValueError):
        to_decimal("invalido")


def test_format_period_variants() -> None:
    assert format_period(date(2026, 12, 9), date(2026, 12, 9)) == "09 dic 2026"
    assert (
        format_period(date(2025, 12, 1), date(2025, 12, 31))
        == "01 – 31 diciembre 2025"
    )
    assert (
        format_period(date(2026, 2, 28), date(2026, 3, 5))
        == "28 febrero – 05 marzo 2026"
    )
    assert (
        format_period(date(2025, 12, 31), date(2026, 1, 2))
        == "31 dic 2025 – 02 ene 2026"
    )


def test_initials_and_first_name() -> None:
    assert initials("Ana María Pérez") == "AP"
    assert initials("Ana") == "AN"
    assert initials("   ") == "K"
    assert first_name("  Ana María Pérez ") == "Ana"
    assert first_name("") == "usuario"


def test_resolve_period_boundaries() -> None:
    today = date(2026, 1, 15)

    current = resolve_period("current_month", today)
    assert (current.start, current.end) == (date(2026, 1, 1), date(2026, 1, 31))

    previous = resolve_period("last_month", today)
    assert (previous.start, previous.end) == (date(2025, 12, 1), date(2025, 12, 31))

    last_30 = resolve_period("last_30_days", today)
    assert (last_30.start, last_30.end) == (date(2025, 12, 17), date(2026, 1, 15))

    year = resolve_period("current_year", today)
    assert (year.start, year.end) == (date(2026, 1, 1), date(2026, 1, 15))

    fallback = resolve_period("desconocido", today)
    assert fallback.key == "current_month"
    assert fallback.label == "Este mes"


def test_leap_year_and_month_arithmetic() -> None:
    assert last_day_of_month(date(2024, 2, 10)) == date(2024, 2, 29)
    assert last_day_of_month(date(2026, 2, 10)) == date(2026, 2, 28)
    assert month_start(date(2026, 1, 15), -1) == date(2025, 12, 1)
    assert month_start(date(2025, 12, 15), 1) == date(2026, 1, 1)
