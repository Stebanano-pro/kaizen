"""Gráficos Plotly integrados en NiceGUI."""

from __future__ import annotations

import plotly.graph_objects as go

from app.services.dto import FinanceSummary
from app.ui.theme import BODY, MUTED, PRIMARY
from app.utils.formatting import format_money

PALETTE = (
    "#0C5C51",
    "#2E8B7E",
    "#6FB3A4",
    "#C8A24A",
    "#D9BE7A",
    "#415B9B",
    "#B45309",
    "#8A6A18",
    "#5D6B67",
    "#A7B3AF",
)


def expense_donut(summary: FinanceSummary, *, currency: str = "COP") -> go.Figure:
    labels = [item.name for item in summary.by_category]
    values = [float(item.total) for item in summary.by_category]
    colors = [PALETTE[index % len(PALETTE)] for index in range(len(labels))]

    figure = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.64,
                sort=False,
                textinfo="none",
                hovertemplate="<b>%{label}</b><br>%{value:,.2f}<br>%{percent}<extra></extra>",
                marker={"colors": colors, "line": {"color": "#FFFFFF", "width": 2}},
            )
        ]
    )
    figure.update_layout(
        margin={"l": 6, "r": 6, "t": 6, "b": 6},
        showlegend=True,
        legend={
            "orientation": "v",
            "x": 0.66,
            "y": 0.5,
            "xanchor": "left",
            "yanchor": "middle",
            "font": {"family": "Inter, Segoe UI, sans-serif", "size": 11, "color": BODY},
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, Segoe UI, sans-serif", "color": BODY},
        annotations=[
            {
                "text": (
                    f"<span style='font-size:10px;color:{MUTED}'>Gastos</span><br>"
                    f"<b style='font-size:15px;color:{PRIMARY}'>"
                    f"{format_money(summary.expense, currency=currency)}</b>"
                ),
                "x": 0.33,
                "y": 0.5,
                "showarrow": False,
                "font": {"family": "Inter, Segoe UI, sans-serif"},
            }
        ],
        hoverlabel={"font": {"family": "Inter, Segoe UI, sans-serif"}},
    )
    return figure


__all__ = ["expense_donut"]
