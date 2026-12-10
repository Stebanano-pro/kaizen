"""Objetos de transferencia entre servicios y la interfaz.

Evitan que las páginas manipulen entidades ORM adjuntas a una sesión cerrada.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal

from app.database.models.category import Category
from app.database.models.enums import TransactionType
from app.database.models.transaction import Transaction
from app.database.models.user import User


@dataclass(frozen=True, slots=True)
class UserDTO:
    id: int
    full_name: str
    email: str
    is_active: bool
    created_at: datetime

    @classmethod
    def from_entity(cls, user: User) -> "UserDTO":
        return cls(
            id=user.id,
            full_name=user.full_name,
            email=user.email,
            is_active=user.is_active,
            created_at=user.created_at,
        )


@dataclass(frozen=True, slots=True)
class CategoryDTO:
    id: int
    name: str
    kind: TransactionType
    description: str | None
    created_at: datetime
    transaction_count: int = 0

    @classmethod
    def from_entity(cls, category: Category, *, transaction_count: int = 0) -> "CategoryDTO":
        return cls(
            id=category.id,
            name=category.name,
            kind=category.kind,
            description=category.description,
            created_at=category.created_at,
            transaction_count=transaction_count,
        )


@dataclass(frozen=True, slots=True)
class TransactionDTO:
    id: int
    category_id: int
    category_name: str
    kind: TransactionType
    amount: Decimal
    occurred_on: date
    description: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_entity(cls, transaction: Transaction) -> "TransactionDTO":
        return cls(
            id=transaction.id,
            category_id=transaction.category_id,
            category_name=transaction.category.name,
            kind=transaction.category.kind,
            amount=transaction.amount,
            occurred_on=transaction.occurred_on,
            description=transaction.description,
            created_at=transaction.created_at,
            updated_at=transaction.updated_at,
        )


@dataclass(frozen=True, slots=True)
class CategoryTotal:
    category_id: int
    name: str
    total: Decimal
    count: int


@dataclass(frozen=True, slots=True)
class TransactionTotals:
    income: Decimal = Decimal("0.00")
    expense: Decimal = Decimal("0.00")
    count: int = 0

    @property
    def balance(self) -> Decimal:
        return (self.income - self.expense).quantize(Decimal("0.01"))


@dataclass(frozen=True, slots=True)
class FinanceSummary:
    income: Decimal = Decimal("0.00")
    expense: Decimal = Decimal("0.00")
    count: int = 0
    by_category: tuple[CategoryTotal, ...] = field(default_factory=tuple)

    @property
    def balance(self) -> Decimal:
        return (self.income - self.expense).quantize(Decimal("0.01"))


__all__ = [
    "CategoryDTO",
    "CategoryTotal",
    "FinanceSummary",
    "TransactionDTO",
    "TransactionTotals",
    "UserDTO",
]
