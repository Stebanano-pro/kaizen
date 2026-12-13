"""Acceso a datos de transacciones, con aislamiento por usuario."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session, contains_eager

from app.database.models.category import Category
from app.database.models.enums import TransactionType
from app.database.models.transaction import Transaction
from app.schemas.user import TransactionFilter


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class TransactionRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(
        self,
        *,
        user_id: int,
        category_id: int,
        amount: Decimal,
        occurred_on: date,
        description: str,
    ) -> Transaction:
        transaction = Transaction(
            user_id=user_id,
            category_id=category_id,
            amount=amount,
            occurred_on=occurred_on,
            description=description,
        )
        self.session.add(transaction)
        self.session.flush()
        # Vuelve a cargar la categoría para construir el DTO sin lazy loading.
        self.session.refresh(transaction, attribute_names=["category"])
        return transaction

    def get_for_user(self, transaction_id: int, user_id: int) -> Transaction | None:
        stmt = (
            select(Transaction)
            .join(Transaction.category)
            .options(contains_eager(Transaction.category))
            .where(
                Transaction.id == transaction_id,
                Transaction.user_id == user_id,
            )
        )
        return self.session.execute(stmt).scalar_one_or_none()

    def _conditions(self, user_id: int, filters: TransactionFilter) -> list:
        conditions = [Transaction.user_id == user_id]
        if filters.start_date is not None:
            conditions.append(Transaction.occurred_on >= filters.start_date)
        if filters.end_date is not None:
            conditions.append(Transaction.occurred_on <= filters.end_date)
        if filters.kind is not None:
            conditions.append(Category.kind == filters.kind)
        if filters.category_id is not None:
            conditions.append(Transaction.category_id == filters.category_id)
        if filters.search:
            pattern = f"%{_escape_like(filters.search)}%"
            conditions.append(Transaction.description.ilike(pattern, escape="\\"))
        return conditions

    def list_for_user(
        self,
        user_id: int,
        filters: TransactionFilter | None = None,
    ) -> list[Transaction]:
        filters = filters or TransactionFilter()
        stmt = (
            select(Transaction)
            .join(Transaction.category)
            .options(contains_eager(Transaction.category))
            .where(*self._conditions(user_id, filters))
            .order_by(Transaction.occurred_on.desc(), Transaction.id.desc())
            .limit(filters.limit)
        )
        return list(self.session.execute(stmt).scalars().all())

    def list_for_export(
        self,
        user_id: int,
        filters: TransactionFilter | None = None,
    ) -> list[Transaction]:
        """Todas las transacciones filtradas, sin el límite de la vista."""
        filters = filters or TransactionFilter()
        stmt = (
            select(Transaction)
            .join(Transaction.category)
            .options(contains_eager(Transaction.category))
            .where(*self._conditions(user_id, filters))
            .order_by(Transaction.occurred_on.desc(), Transaction.id.desc())
        )
        return list(self.session.execute(stmt).scalars().all())

    def summary(
        self,
        user_id: int,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> tuple[Decimal, Decimal, int]:
        income_expr = func.coalesce(
            func.sum(
                case((Category.kind == TransactionType.INCOME, Transaction.amount), else_=0)
            ),
            0,
        )
        expense_expr = func.coalesce(
            func.sum(
                case((Category.kind == TransactionType.EXPENSE, Transaction.amount), else_=0)
            ),
            0,
        )
        stmt = (
            select(income_expr, expense_expr, func.count(Transaction.id))
            .join(Category, Transaction.category_id == Category.id)
            .where(Transaction.user_id == user_id)
        )
        if start_date is not None:
            stmt = stmt.where(Transaction.occurred_on >= start_date)
        if end_date is not None:
            stmt = stmt.where(Transaction.occurred_on <= end_date)
        row = self.session.execute(stmt).one()
        income = Decimal(str(row[0] or 0)).quantize(Decimal("0.01"))
        expense = Decimal(str(row[1] or 0)).quantize(Decimal("0.01"))
        return income, expense, int(row[2] or 0)

    def summary_for_filters(
        self,
        user_id: int,
        filters: TransactionFilter,
    ) -> tuple[Decimal, Decimal, int]:
        income_expr = func.coalesce(
            func.sum(
                case((Category.kind == TransactionType.INCOME, Transaction.amount), else_=0)
            ),
            0,
        )
        expense_expr = func.coalesce(
            func.sum(
                case((Category.kind == TransactionType.EXPENSE, Transaction.amount), else_=0)
            ),
            0,
        )
        stmt = (
            select(income_expr, expense_expr, func.count(Transaction.id))
            .join(Category, Transaction.category_id == Category.id)
            .where(*self._conditions(user_id, filters))
        )
        row = self.session.execute(stmt).one()
        income = Decimal(str(row[0] or 0)).quantize(Decimal("0.01"))
        expense = Decimal(str(row[1] or 0)).quantize(Decimal("0.01"))
        return income, expense, int(row[2] or 0)

    def expense_breakdown(
        self,
        user_id: int,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[tuple[int, str, Decimal, int]]:
        stmt = (
            select(
                Category.id,
                Category.name,
                func.sum(Transaction.amount),
                func.count(Transaction.id),
            )
            .join(Category, Transaction.category_id == Category.id)
            .where(
                Transaction.user_id == user_id,
                Category.kind == TransactionType.EXPENSE,
            )
            .group_by(Category.id, Category.name)
            .order_by(func.sum(Transaction.amount).desc())
        )
        if start_date is not None:
            stmt = stmt.where(Transaction.occurred_on >= start_date)
        if end_date is not None:
            stmt = stmt.where(Transaction.occurred_on <= end_date)
        rows = self.session.execute(stmt).all()
        return [
            (
                int(row[0]),
                str(row[1]),
                Decimal(str(row[2] or 0)).quantize(Decimal("0.01")),
                int(row[3] or 0),
            )
            for row in rows
        ]

    def has_any(self, user_id: int) -> bool:
        stmt = select(Transaction.id).where(Transaction.user_id == user_id).limit(1)
        return self.session.execute(stmt).first() is not None

    def delete(self, transaction: Transaction) -> None:
        self.session.delete(transaction)
        self.session.flush()


__all__ = ["TransactionRepository"]
