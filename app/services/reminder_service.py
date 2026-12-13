"""Reglas de negocio de los recordatorios de pago (RF10)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.database.models.category import Category
from app.database.models.enums import ReminderStatus, TransactionType
from app.repositories.reminder_repository import ReminderRepository
from app.schemas.user import ReminderCreate, ReminderPayment, ReminderUpdate, TransactionCreate
from app.services.dto import ReminderDTO
from app.services.transaction_service import TransactionService
from app.utils.logging import get_logger

logger = get_logger(__name__)


class ReminderService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.reminders = ReminderRepository(session)

    def _owned_category(self, user_id: int, category_id: int) -> Category:
        category = self.session.get(Category, category_id)
        if category is None or category.user_id != user_id:
            raise NotFoundError("La categoría no existe o no pertenece a tu cuenta.")
        if category.kind is not TransactionType.EXPENSE:
            raise ConflictError("El recordatorio debe usar una categoría de gasto.")
        return category

    def _validated_category_id(self, user_id: int, category_id: int | None) -> int | None:
        if category_id is None:
            return None
        return self._owned_category(user_id, category_id).id

    def list(self, user_id: int) -> list[ReminderDTO]:
        return [
            ReminderDTO.from_entity(reminder)
            for reminder in self.reminders.list_for_user(user_id)
        ]

    def pending_count(self, user_id: int) -> int:
        return self.reminders.pending_count(user_id)

    def create(self, user_id: int, payload: ReminderCreate) -> ReminderDTO:
        category_id = self._validated_category_id(user_id, payload.category_id)
        reminder = self.reminders.add(
            user_id=user_id,
            title=payload.title,
            description=payload.description,
            amount=payload.amount,
            start_date=payload.start_date,
            due_date=payload.due_date,
            category_id=category_id,
        )
        logger.info("Recordatorio creado (id=%s, usuario=%s)", reminder.id, user_id)
        return ReminderDTO.from_entity(reminder)

    def update(
        self,
        user_id: int,
        reminder_id: int,
        payload: ReminderUpdate,
    ) -> ReminderDTO:
        reminder = self.reminders.get_for_user(reminder_id, user_id)
        if reminder is None:
            raise NotFoundError("El recordatorio no existe o no pertenece a tu cuenta.")
        if reminder.status is not ReminderStatus.PENDING:
            raise ConflictError(
                "Solo puedes editar recordatorios pendientes. "
                "Este recordatorio ya fue pagado u omitido."
            )

        reminder.title = payload.title
        reminder.description = payload.description
        reminder.amount = payload.amount
        reminder.start_date = payload.start_date
        reminder.due_date = payload.due_date
        reminder.category_id = self._validated_category_id(user_id, payload.category_id)
        self.session.flush()
        self.session.refresh(reminder, attribute_names=["category"])
        logger.info("Recordatorio actualizado (id=%s, usuario=%s)", reminder_id, user_id)
        return ReminderDTO.from_entity(reminder)

    def delete(self, user_id: int, reminder_id: int) -> None:
        reminder = self.reminders.get_for_user(reminder_id, user_id)
        if reminder is None:
            raise NotFoundError("El recordatorio no existe o no pertenece a tu cuenta.")
        self.reminders.delete(reminder)
        logger.info("Recordatorio eliminado (id=%s, usuario=%s)", reminder_id, user_id)

    def mark_paid(
        self,
        user_id: int,
        reminder_id: int,
        payment: ReminderPayment,
    ) -> ReminderDTO:
        reminder = self.reminders.get_for_user(reminder_id, user_id)
        if reminder is None:
            raise NotFoundError("El recordatorio no existe o no pertenece a tu cuenta.")
        if reminder.status is not ReminderStatus.PENDING:
            raise ConflictError("Este recordatorio ya fue pagado u omitido.")

        category_id = payment.category_id or reminder.category_id
        if category_id is None:
            raise ConflictError(
                "Selecciona una categoría de gasto antes de marcar el pago."
            )

        description = f"Pago: {reminder.title}"[:255]
        transaction = TransactionService(self.session).create(
            user_id,
            TransactionCreate(
                category_id=category_id,
                amount=payment.amount,
                occurred_on=payment.occurred_on,
                description=description,
                kind=TransactionType.EXPENSE,
            ),
        )

        reminder.status = ReminderStatus.COMPLETED
        reminder.transaction_id = transaction.id
        reminder.amount = payment.amount
        reminder.category_id = category_id
        self.session.flush()
        self.session.refresh(reminder, attribute_names=["category", "transaction"])
        logger.info(
            "Recordatorio pagado (id=%s, movimiento=%s, usuario=%s)",
            reminder_id,
            transaction.id,
            user_id,
        )
        return ReminderDTO.from_entity(reminder)


__all__ = ["ReminderService"]
