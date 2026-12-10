"""Módulo de reportes y exportación (planificado)."""

from __future__ import annotations

from app.services.dto import UserDTO
from app.ui.components.cards import page_header
from app.ui.components.feedback import placeholder_panel
from app.ui.page import authenticated_page


@authenticated_page(path="/reports", title="Reportes", active="reports")
def reports_page(user: UserDTO) -> None:
    page_header(
        eyebrow="Análisis",
        title="Reportes",
        subtitle=(
            "Exporta tu historial y balances. La visualización del dashboard ya usa datos "
            "reales; la generación de archivos Excel y PDF se implementará después."
        ),
    )
    placeholder_panel(
        icon="bar_chart",
        title="La exportación de reportes aún no está habilitada",
        description=(
            "Esta entrega deja preparadas las dependencias OpenPyXL y ReportLab, pero no "
            "genera archivos para no aparentar una funcionalidad que todavía no existe. "
            "El dashboard sí presenta el balance y la distribución de gastos del periodo."
        ),
        planned_items=[
            "Exportar transacciones filtradas a Excel (.xlsx)",
            "Generar un PDF con balances y desglose por categoría",
            "Incluir el periodo y los totales del reporte",
            "Descargar el archivo desde la interfaz NiceGUI",
        ],
        note=(
            "Estado honesto: no se crean archivos de ejemplo ni se simula una descarga. "
            "La exportación corresponde al incremento de reportes del documento."
        ),
    )


__all__ = ["reports_page"]
