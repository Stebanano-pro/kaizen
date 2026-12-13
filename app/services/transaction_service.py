"""Reglas de negocio de ingresos y gastos."""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.database.models.category import Category
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.user import TransactionCreate, TransactionFilter, TransactionUpdate
from app.services.dto import TransactionDTO, TransactionTotals
from app.utils.logging import get_logger

logger = get_logger(__name__)


class TransactionService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.transactions = TransactionRepository(session)

    def _owned_category(self, user_id: int, category_id: int) -> Category:
        category = self.session.get(Category, category_id)
        if category is None or category.user_id != user_id:
            raise NotFoundError("La categoría no existe o no pertenece a tu cuenta.")
        return category

    def _validated_amount(self, amount: Decimal) -> Decimal:
        normalized = amount.quantize(Decimal("0.01"))
        if normalized <= 0:
            raise ConflictError("El monto debe ser mayor que cero.")
        return normalized

    def create(self, user_id: int, payload: TransactionCreate) -> TransactionDTO:
        category = self._owned_category(user_id, payload.category_id)
        if payload.kind is not None and payload.kind != category.kind:
            raise ConflictError("El tipo del movimiento no coincide con la categoría.")
        transaction = self.transactions.add(
            user_id=user_id,
            category_id=category.id,
            amount=self._validated_amount(payload.amount),
            occurred_on=payload.occurred_on,
            description=payload.description,
        )
        logger.info("Movimiento creado (id=%s, usuario=%s)", transaction.id, user_id)
        return TransactionDTO.from_entity(transaction)

    def update(
        self,
        user_id: int,
        transaction_id: int,
        payload: TransactionUpdate,
    ) -> TransactionDTO:
        transaction = self.transactions.get_for_user(transaction_id, user_id)
        if transaction is None:
            raise NotFoundError("El movimiento no existe o no pertenece a tu cuenta.")

        category = self._owned_category(user_id, payload.category_id)
        if payload.kind is not None and payload.kind != category.kind:
            raise ConflictError("El tipo del movimiento no coincide con la categoría.")

        transaction.category_id = category.id
        transaction.amount = self._validated_amount(payload.amount)
        transaction.occurred_on = payload.occurred_on
        transaction.description = payload.description
        self.session.flush()
        self.session.refresh(transaction, attribute_names=["category"])
        logger.info("Movimiento actualizado (id=%s, usuario=%s)", transaction_id, user_id)
        return TransactionDTO.from_entity(transaction)

    def delete(self, user_id: int, transaction_id: int) -> None:
        transaction = self.transactions.get_for_user(transaction_id, user_id)
        if transaction is None:
            raise NotFoundError("El movimiento no existe o no pertenece a tu cuenta.")
        self.transactions.delete(transaction)
        logger.info("Movimiento eliminado (id=%s, usuario=%s)", transaction_id, user_id)

    def list(
        self,
        user_id: int,
        filters: TransactionFilter | None = None,
    ) -> list[TransactionDTO]:
        transactions = self.transactions.list_for_user(user_id, filters)
        return [TransactionDTO.from_entity(transaction) for transaction in transactions]

    def list_for_export(
        self,
        user_id: int,
        filters: TransactionFilter | None = None,
    ) -> list[TransactionDTO]:
        transactions = self.transactions.list_for_export(user_id, filters)
        return [TransactionDTO.from_entity(transaction) for transaction in transactions]

    def totals(
        self,
        user_id: int,
        filters: TransactionFilter | None = None,
    ) -> TransactionTotals:
        income, expense, count = self.transactions.summary_for_filters(
            user_id, filters or TransactionFilter(limit=1)
        )
        return TransactionTotals(income=income, expense=expense, count=count)

    def has_any(self, user_id: int) -> bool:
        return self.transactions.has_any(user_id)


__all__ = ["TransactionService"]
