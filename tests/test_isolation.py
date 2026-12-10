"""Aislamiento de datos entre cuentas.

Kaizen es una aplicación multiusuario: ninguna consulta de categorías,
movimientos o resumen debe mezclar información de dos cuentas.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from app.core.exceptions import NotFoundError
from app.database.models.enums import TransactionType
from app.schemas.user import (
    CategoryCreate,
    CategoryUpdate,
    TransactionCreate,
    TransactionFilter,
    TransactionUpdate,
)
from app.services.category_service import CategoryService
from app.services.dashboard_service import DashboardService
from app.services.transaction_service import TransactionService
from app.utils.periods import resolve_period


def _categories(session, user_id: int):
    return {category.name: category for category in CategoryService(session).list(user_id)}


def test_categories_and_transactions_are_isolated(database, register_user) -> None:
    ana = register_user(email="ana@example.com")
    beto = register_user(full_name="Beto Ruiz", email="beto@example.com")

    with database.session() as session:
        ana_categories = _categories(session, ana.id)
        beto_categories = _categories(session, beto.id)
        assert len(ana_categories) == len(beto_categories) == 10

        ana_expense = TransactionService(session).create(
            ana.id,
            TransactionCreate(
                category_id=ana_categories["Alimentación"].id,
                amount=Decimal("18000"),
                occurred_on=date.today(),
                description="Mercado de Ana",
            ),
        )
        beto_expense = TransactionService(session).create(
            beto.id,
            TransactionCreate(
                category_id=beto_categories["Transporte"].id,
                amount=Decimal("7500"),
                occurred_on=date.today(),
                description="Bus de Beto",
            ),
        )

    with database.session() as session:
        ana_items = TransactionService(session).list(ana.id)
        beto_items = TransactionService(session).list(beto.id)
        assert [item.id for item in ana_items] == [ana_expense.id]
        assert [item.id for item in beto_items] == [beto_expense.id]

        ana_totals = TransactionService(session).totals(ana.id, TransactionFilter())
        beto_totals = TransactionService(session).totals(beto.id, TransactionFilter())
        assert ana_totals.expense == Decimal("18000.00")
        assert beto_totals.expense == Decimal("7500.00")
        assert ana_totals.count == beto_totals.count == 1

        ana_summary = DashboardService(session).summary(
            ana.id, resolve_period("current_month")
        )
        assert ana_summary.count == 1
        assert ana_summary.by_category[0].name == "Alimentación"
        assert [item.id for item in DashboardService(session).recent(beto.id)] == [
            beto_expense.id
        ]


def test_foreign_resources_cannot_be_modified_or_deleted(database, register_user) -> None:
    ana = register_user(email="ana@example.com")
    beto = register_user(full_name="Beto Ruiz", email="beto@example.com")

    with database.session() as session:
        beto_category = _categories(session, beto.id)["Ocio"]
        beto_transaction = TransactionService(session).create(
            beto.id,
            TransactionCreate(
                category_id=beto_category.id,
                amount=Decimal("12000"),
                occurred_on=date.today(),
                description="Cine de Beto",
            ),
        )

    with database.session() as session:
        categories = CategoryService(session)
        with pytest.raises(NotFoundError):
            categories.update(
                ana.id,
                beto_category.id,
                CategoryUpdate(name="Secuestrada", kind=TransactionType.EXPENSE),
            )
        with pytest.raises(NotFoundError):
            categories.delete(ana.id, beto_category.id)

        transactions = TransactionService(session)
        with pytest.raises(NotFoundError):
            transactions.update(
                ana.id,
                beto_transaction.id,
                TransactionUpdate(
                    category_id=_categories(session, ana.id)["Ocio"].id,
                    amount=Decimal("1"),
                    occurred_on=date.today(),
                    description="Intento ajeno",
                ),
            )
        with pytest.raises(NotFoundError):
            transactions.delete(ana.id, beto_transaction.id)

    with database.session() as session:
        still_there = TransactionService(session).list(beto.id)
        assert [item.id for item in still_there] == [beto_transaction.id]
        assert still_there[0].description == "Cine de Beto"


def test_two_users_may_reuse_the_same_category_name(database, register_user) -> None:
    ana = register_user(email="ana@example.com")
    beto = register_user(full_name="Beto Ruiz", email="beto@example.com")

    with database.session() as session:
        created_ana = CategoryService(session).create(
            ana.id,
            CategoryCreate(name="Mascotas", kind=TransactionType.EXPENSE),
        )
        created_beto = CategoryService(session).create(
            beto.id,
            CategoryCreate(name="Mascotas", kind=TransactionType.EXPENSE),
        )
        assert created_ana.id != created_beto.id
        assert [category.name for category in CategoryService(session).list(ana.id)].count(
            "Mascotas"
        ) == 1
