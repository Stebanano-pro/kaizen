"""Acceso a datos de categorías, siempre acotado al usuario propietario."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.models.category import Category
from app.database.models.enums import TransactionType
from app.database.models.transaction import Transaction


class CategoryRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(
        self,
        *,
        user_id: int,
        name: str,
        kind: TransactionType,
        description: str | None = None,
    ) -> Category:
        category = Category(
            user_id=user_id,
            name=name,
            kind=kind,
            description=description,
        )
        self.session.add(category)
        self.session.flush()
        return category

    def get_for_user(self, category_id: int, user_id: int) -> Category | None:
        stmt = select(Category).where(
            Category.id == category_id,
            Category.user_id == user_id,
        )
        return self.session.execute(stmt).scalar_one_or_none()

    def list_with_counts(
        self,
        user_id: int,
        *,
        kind: TransactionType | None = None,
    ) -> list[tuple[Category, int]]:
        count_subquery = (
            select(
                Transaction.category_id.label("category_id"),
                func.count(Transaction.id).label("transaction_count"),
            )
            .where(Transaction.user_id == user_id)
            .group_by(Transaction.category_id)
            .subquery()
        )
        stmt = (
            select(
                Category,
                func.coalesce(count_subquery.c.transaction_count, 0).label("transaction_count"),
            )
            .outerjoin(count_subquery, count_subquery.c.category_id == Category.id)
            .where(Category.user_id == user_id)
            .order_by(Category.kind.asc(), func.lower(Category.name).asc())
        )
        if kind is not None:
            stmt = stmt.where(Category.kind == kind)
        rows = self.session.execute(stmt).all()
        return [(row[0], int(row[1])) for row in rows]

    def name_exists(
        self,
        user_id: int,
        name: str,
        kind: TransactionType,
        *,
        exclude_category_id: int | None = None,
    ) -> bool:
        stmt = select(Category.id).where(
            Category.user_id == user_id,
            func.lower(Category.name) == name.strip().lower(),
            Category.kind == kind,
        )
        if exclude_category_id is not None:
            stmt = stmt.where(Category.id != exclude_category_id)
        return self.session.execute(stmt.limit(1)).first() is not None

    def count_transactions(self, category_id: int, user_id: int) -> int:
        stmt = select(func.count(Transaction.id)).where(
            Transaction.category_id == category_id,
            Transaction.user_id == user_id,
        )
        return int(self.session.execute(stmt).scalar_one() or 0)

    def delete(self, category: Category) -> None:
        self.session.delete(category)
        self.session.flush()


__all__ = ["CategoryRepository"]
