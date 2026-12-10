from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.core.exceptions import ConflictError, NotFoundError
from app.database.models.enums import TransactionType
from app.schemas.user import CategoryCreate, CategoryUpdate, TransactionCreate, TransactionFilter, TransactionUpdate
from app.services.category_service import CategoryService
from app.services.dashboard_service import DashboardService
from app.services.transaction_service import TransactionService
from app.utils.periods import resolve_period


def find_category(categories, name: str):
    return next(category for category in categories if category.name == name)


def test_category_crud_and_duplicate_validation(database, register_user) -> None:
    user = register_user()
    with database.session() as session:
        service = CategoryService(session)
        created = service.create(
            user.id,
            CategoryCreate(
                name="Mascotas",
                kind=TransactionType.EXPENSE,
                description="Comida y veterinario",
            ),
        )
        assert created.name == "Mascotas"

        with pytest.raises(ConflictError):
            service.create(
                user.id,
                CategoryCreate(name="mascotas", kind=TransactionType.EXPENSE),
            )

        updated = service.update(
            user.id,
            created.id,
            CategoryUpdate(
                name="Mascotas y hogar",
                kind=TransactionType.EXPENSE,
                description=None,
            ),
        )
        assert updated.name == "Mascotas y hogar"
        assert updated.description is None

        service.delete(user.id, created.id)
        names = [category.name for category in service.list(user.id)]
        assert "Mascotas y hogar" not in names


def test_category_with_transactions_cannot_change_kind_or_be_deleted(database, register_user) -> None:
    user = register_user()
    with database.session() as session:
        categories = CategoryService(session).list(user.id)
        food = find_category(categories, "Alimentación")
        TransactionService(session).create(
            user.id,
            TransactionCreate(
                category_id=food.id,
                amount=Decimal("25000"),
                occurred_on=date.today(),
                description="Mercado",
            ),
        )

    with database.session() as session:
        service = CategoryService(session)
        with pytest.raises(ConflictError):
            service.update(
                user.id,
                food.id,
                CategoryUpdate(name=food.name, kind=TransactionType.INCOME),
            )
        with pytest.raises(ConflictError):
            service.delete(user.id, food.id)


def test_transaction_crud_totals_and_filters(database, register_user) -> None:
    user = register_user()
    today = date.today()
    with database.session() as session:
        categories = CategoryService(session).list(user.id)
        food = find_category(categories, "Alimentación")
        salary = find_category(categories, "Salario")
        service = TransactionService(session)

        expense = service.create(
            user.id,
            TransactionCreate(
                category_id=food.id,
                amount=Decimal("25000.50"),
                occurred_on=today,
                description="Mercado semanal",
                kind=TransactionType.EXPENSE,
            ),
        )
        income = service.create(
            user.id,
            TransactionCreate(
                category_id=salary.id,
                amount=Decimal("1000000"),
                occurred_on=today - timedelta(days=2),
                description="Salario mensual",
                kind=TransactionType.INCOME,
            ),
        )

        assert expense.amount == Decimal("25000.50")
        assert expense.kind == TransactionType.EXPENSE
        assert income.kind == TransactionType.INCOME

        totals = service.totals(user.id, TransactionFilter())
        assert totals.count == 2
        assert totals.income == Decimal("1000000.00")
        assert totals.expense == Decimal("25000.50")
        assert totals.balance == Decimal("974999.50")

        only_expenses = service.list(
            user.id, TransactionFilter(kind=TransactionType.EXPENSE)
        )
        assert [item.id for item in only_expenses] == [expense.id]

        search = service.list(user.id, TransactionFilter(search="salario"))
        assert [item.id for item in search] == [income.id]

        filtered_totals = service.totals(
            user.id, TransactionFilter(kind=TransactionType.EXPENSE)
        )
        assert filtered_totals.count == 1
        assert filtered_totals.expense == Decimal("25000.50")

        updated = service.update(
            user.id,
            expense.id,
            TransactionUpdate(
                category_id=salary.id,
                amount=Decimal("30000"),
                occurred_on=today,
                description="Bono",
                kind=TransactionType.INCOME,
            ),
        )
        assert updated.kind == TransactionType.INCOME
        assert updated.amount == Decimal("30000.00")

        service.delete(user.id, expense.id)
        assert service.has_any(user.id) is True

        service.delete(user.id, income.id)
        assert service.has_any(user.id) is False
        assert service.list(user.id) == []


def test_dashboard_summary_uses_only_period_data(database, register_user) -> None:
    user = register_user()
    today = date.today()
    with database.session() as session:
        categories = CategoryService(session).list(user.id)
        food = find_category(categories, "Alimentación")
        salary = find_category(categories, "Salario")
        service = TransactionService(session)
        service.create(
            user.id,
            TransactionCreate(
                category_id=food.id,
                amount=Decimal("15000"),
                occurred_on=today,
                description="Almuerzo",
            ),
        )
        service.create(
            user.id,
            TransactionCreate(
                category_id=salary.id,
                amount=Decimal("500000"),
                occurred_on=today,
                description="Pago parcial",
            ),
        )

    with database.session() as session:
        summary = DashboardService(session).summary(user.id, resolve_period("current_month", today))
        assert summary.income == Decimal("500000.00")
        assert summary.expense == Decimal("15000.00")
        assert summary.balance == Decimal("485000.00")
        assert summary.count == 2
        assert summary.by_category[0].name == "Alimentación"
        assert summary.by_category[0].total == Decimal("15000.00")


def test_transaction_rejects_foreign_category(database, register_user) -> None:
    first = register_user(email="ana@example.com")
    second = register_user(full_name="Beto Ruiz", email="beto@example.com")
    with database.session() as session:
        second_categories = CategoryService(session).list(second.id)
        foreign = second_categories[0]
        service = TransactionService(session)
        with pytest.raises(NotFoundError):
            service.create(
                first.id,
                TransactionCreate(
                    category_id=foreign.id,
                    amount=Decimal("10"),
                    occurred_on=date.today(),
                    description="Intento ajeno",
                ),
            )
        with pytest.raises(NotFoundError):
            service.update(
                first.id,
                999999,
                TransactionUpdate(
                    category_id=foreign.id,
                    amount=Decimal("10"),
                    occurred_on=date.today(),
                    description="No existe",
                ),
            )
