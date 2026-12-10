"""Reglas de negocio de categorías."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.database.models.enums import TransactionType
from app.repositories.category_repository import CategoryRepository
from app.schemas.user import CategoryCreate, CategoryUpdate
from app.services.dto import CategoryDTO
from app.utils.logging import get_logger

logger = get_logger(__name__)


class CategoryService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.categories = CategoryRepository(session)

    def list(self, user_id: int, *, kind: TransactionType | None = None) -> list[CategoryDTO]:
        rows = self.categories.list_with_counts(user_id, kind=kind)
        return [
            CategoryDTO.from_entity(category, transaction_count=count)
            for category, count in rows
        ]

    def create(self, user_id: int, payload: CategoryCreate) -> CategoryDTO:
        if self.categories.name_exists(user_id, payload.name, payload.kind):
            raise ConflictError("Ya existe una categoría con ese nombre y tipo.")

        category = self.categories.add(
            user_id=user_id,
            name=payload.name,
            kind=payload.kind,
            description=payload.description,
        )
        logger.info("Categoría creada (id=%s, usuario=%s)", category.id, user_id)
        return CategoryDTO.from_entity(category)

    def update(self, user_id: int, category_id: int, payload: CategoryUpdate) -> CategoryDTO:
        category = self.categories.get_for_user(category_id, user_id)
        if category is None:
            raise NotFoundError("La categoría no existe o no pertenece a tu cuenta.")

        transaction_count = self.categories.count_transactions(category_id, user_id)
        if payload.kind != category.kind and transaction_count > 0:
            raise ConflictError(
                "No puedes cambiar el tipo de una categoría que ya tiene movimientos."
            )
        if self.categories.name_exists(
            user_id,
            payload.name,
            payload.kind,
            exclude_category_id=category_id,
        ):
            raise ConflictError("Ya existe una categoría con ese nombre y tipo.")

        category.name = payload.name
        category.kind = payload.kind
        category.description = payload.description
        self.session.flush()
        logger.info("Categoría actualizada (id=%s, usuario=%s)", category_id, user_id)
        return CategoryDTO.from_entity(category, transaction_count=transaction_count)

    def delete(self, user_id: int, category_id: int) -> None:
        category = self.categories.get_for_user(category_id, user_id)
        if category is None:
            raise NotFoundError("La categoría no existe o no pertenece a tu cuenta.")
        transaction_count = self.categories.count_transactions(category_id, user_id)
        if transaction_count > 0:
            raise ConflictError(
                "No puedes eliminar una categoría con movimientos asociados. "
                "Reasigna o elimina primero esos movimientos."
            )
        self.categories.delete(category)
        logger.info("Categoría eliminada (id=%s, usuario=%s)", category_id, user_id)


__all__ = ["CategoryService"]
