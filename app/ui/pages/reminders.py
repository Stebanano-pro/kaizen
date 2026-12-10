"""Módulo de recordatorios (modelo listo, interfaz en la siguiente fase)."""

from __future__ import annotations

from app.services.dto import UserDTO
from app.ui.components.cards import page_header
from app.ui.components.feedback import placeholder_panel
from app.ui.page import authenticated_page


@authenticated_page(path="/reminders", title="Recordatorios", active="reminders")
def reminders_page(user: UserDTO) -> None:
    page_header(
        eyebrow="Compromisos",
        title="Recordatorios",
        subtitle=(
            "Organiza pagos y fechas límite. Esta sección se encuentra en preparación "
            "y no muestra recordatorios ficticios."
        ),
    )
    placeholder_panel(
        icon="notifications_none",
        title="El módulo de recordatorios aún no está habilitado",
        description=(
            "El modelo contempla título, descripción, monto opcional, fecha límite, "
            "estado y fecha de creación. La interfaz se incorporará en un incremento "
            "posterior junto con el calendario de compromisos."
        ),
        planned_items=[
            "Crear recordatorios con fecha límite",
            "Marcar compromisos como pendientes o completados",
            "Monto opcional asociado al pago",
            "Avisos visuales de próximos vencimientos",
        ],
        note=(
            "Estado honesto: la tabla reminders existe en el modelo y en la migración, "
            "pero el CRUD y los avisos todavía no forman parte de esta entrega."
        ),
    )


__all__ = ["reminders_page"]
