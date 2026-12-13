"""Gráficos Plotly generados con datos reales (RF06)."""

from __future__ import annotations

from decimal import Decimal

from app.services.dto import CategoryTotal, FinanceSummary
from app.ui.components.charts import expense_donut, income_expense_bar


def _summary() -> FinanceSummary:
    return FinanceSummary(
        income=Decimal("1500000.00"),
        expense=Decimal("245000.50"),
        count=4,
        by_category=(
            CategoryTotal(
                category_id=1,
                name="Alimentación",
                total=Decimal("120000.50"),
                count=3,
            ),
        ),
    )


def test_bar_chart_compares_income_and_expense() -> None:
    figure = income_expense_bar(_summary())
    bar = figure.data[0]
    assert tuple(bar.x) == ("Ingresos", "Gastos")
    assert list(bar.y) == [1500000.0, 245000.5]
    assert bar.type == "bar"


def test_donut_uses_expense_categories_and_totals() -> None:
    figure = expense_donut(_summary())
    pie = figure.data[0]
    assert pie.type == "pie"
    assert tuple(pie.labels) == ("Alimentación",)
    assert list(pie.values) == [120000.5]
    assert pie.hole == 0.64


def test_charts_are_empty_but_not_fictitious_without_data() -> None:
    empty = FinanceSummary()
    bar = income_expense_bar(empty)
    assert list(bar.data[0].y) == [0.0, 0.0]
    donut = expense_donut(empty)
    assert list(donut.data[0].values) == []
