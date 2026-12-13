"""Eliminación de cuenta y borrado en cascada controlado (RF09)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from app.core.exceptions import AuthenticationError
from app.database.models.category import Category
from app.database.models.reminder import Reminder
from app.database.models.savings_goal import SavingsGoal
from app.database.models.transaction import Transaction
from app.database.models.user import User
from app.schemas.user import ReminderCreate, TransactionCreate, UserCreate
from app.services.auth_service import AuthService
from app.services.category_service import CategoryService
from app.services.reminder_service import ReminderService
from app.services.transaction_service import TransactionService


def _count(session, model, user_id: int) -> int:
    stmt = select(func.count()).select_from(model).where(model.user_id == user_id)
    return int(session.execute(stmt).scalar_one())


def test_delete_account_rejects_wrong_password(database, register_user) -> None:
    user = register_user(email="ana@example.com", password="Clave1234")
    with database.session() as session:
        with pytest.raises(AuthenticationError):
            AuthService(session).delete_account(user.id, "Incorrecta1")
        assert session.get(User, user.id) is not None


def test_delete_account_removes_owned_data_and_keeps_other_accounts(
    database, register_user
) -> None:
    ana = register_user(email="ana@example.com", password="Clave1234")
    beto = register_user(full_name="Beto Ruiz", email="beto@example.com")

    with database.session() as session:
        categories = CategoryService(session).list(ana.id)
        food = next(item for item in categories if item.name == "Alimentación")
        TransactionService(session).create(
            ana.id,
            TransactionCreate(
                category_id=food.id,
                amount=Decimal("18000"),
                occurred_on=date.today(),
                description="Mercado",
            ),
        )
        ReminderService(session).create(
            ana.id,
            ReminderCreate(
                title="Pago de prueba",
                due_date=date.today(),
                category_id=food.id,
            ),
        )
        session.add(
            SavingsGoal(
                user_id=ana.id,
                name="Viaje",
                target_amount=Decimal("1000000"),
                accumulated_amount=Decimal("250000"),
                start_date=date.today(),
            )
        )
        session.flush()
        assert _count(session, Category, ana.id) == 10
        assert _count(session, Transaction, ana.id) == 1
        assert _count(session, Reminder, ana.id) == 1
        assert _count(session, SavingsGoal, ana.id) == 1

    with database.session() as session:
        AuthService(session).delete_account(ana.id, "Clave1234")

    with database.session() as session:
        assert session.get(User, ana.id) is None
        assert _count(session, Category, ana.id) == 0
        assert _count(session, Transaction, ana.id) == 0
        assert _count(session, Reminder, ana.id) == 0
        assert _count(session, SavingsGoal, ana.id) == 0

        assert session.get(User, beto.id) is not None
        assert _count(session, Category, beto.id) == 10
        assert AuthService(session).authenticate(beto.email, "Clave1234").id == beto.id


def test_deleted_email_can_be_registered_again(database, register_user) -> None:
    user = register_user(email="ana@example.com", password="Clave1234")
    with database.session() as session:
        AuthService(session).delete_account(user.id, "Clave1234")

    with database.session() as session:
        recreated = AuthService(session).register(
            UserCreate(
                full_name="Ana Pérez",
                email="ana@example.com",
                password="Clave1234",
                accept_privacy_policy=True,
            )
        )
        assert recreated.email == "ana@example.com"
        assert recreated.id > 0
        assert AuthService(session).authenticate("ana@example.com", "Clave1234").id == recreated.id
