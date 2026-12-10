"""Cálculo de periodos financieros usados por el dashboard."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from app.utils.formatting import format_period
from app.utils.time import last_day_of_month, month_start


@dataclass(frozen=True, slots=True)
class Period:
    key: str
    label: str
    start: date
    end: date

    @property
    def range_label(self) -> str:
        return format_period(self.start, self.end)


PERIOD_OPTIONS: dict[str, str] = {
    "current_month": "Este mes",
    "last_month": "Mes anterior",
    "last_30_days": "Últimos 30 días",
    "current_year": "Este año",
}


def resolve_period(key: str, today: date | None = None) -> Period:
    """Resuelve un periodo conocido; ante un valor inválido usa el mes actual."""
    today = today or date.today()
    if key == "last_month":
        start = month_start(today, -1)
        end = last_day_of_month(start)
        label = "Mes anterior"
    elif key == "last_30_days":
        start = today - timedelta(days=29)
        end = today
        label = "Últimos 30 días"
    elif key == "current_year":
        start = date(today.year, 1, 1)
        end = today
        label = "Este año"
    else:
        start = month_start(today)
        end = last_day_of_month(today)
        label = "Este mes"
        key = "current_month"
    return Period(key=key, label=label, start=start, end=end)


__all__ = ["PERIOD_OPTIONS", "Period", "resolve_period"]
