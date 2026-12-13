"""Módulo de metas de ahorro (modelo listo, interfaz en la siguiente fase)."""

from __future__ import annotations

from app.services.dto import UserDTO
from app.ui.components.cards import page_header
from app.ui.components.feedback import placeholder_panel
from app.ui.page import authenticated_page


@authenticated_page(path="/savings-goals", title="Metas de ahorro", active="savings")
def savings_goals_page(user: UserDTO) -> None:
    page_header(
        eyebrow="Planificación",
        title="Metas de ahorro",
        subtitle=(
            "Define objetivos concretos y observa tu avance. Esta funcionalidad está "
            "identificada como trabajo futuro en el documento académico y queda fuera "
            "del alcance de esta entrega; no simula metas ni montos."
        ),
    )
    placeholder_panel(
        icon="savings",
        title="Metas de ahorro: trabajo futuro",
        description=(
            "El documento académico incluye esta funcionalidad en la sección «Trabajo "
            "futuro». El diseño de la base de datos ya contempla nombre, descripción, "
            "monto objetivo, monto acumulado, fecha de inicio, fecha límite y estado, "
            "pero la interfaz se implementará después de finalizar el proyecto académico."
        ),
        planned_items=[
            "Crear y editar metas de ahorro",
            "Registrar aportes y calcular el porcentaje de avance",
            "Fecha límite y estado de la meta",
            "Indicadores de progreso en el dashboard",
        ],
        note=(
            "Estado honesto: la tabla savings_goals existe en el modelo y en la migración, "
            "pero el CRUD y sus indicadores están expresamente aplazados (trabajo futuro)."
        ),
    )


__all__ = ["savings_goals_page"]
