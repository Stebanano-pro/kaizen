"""Recordatorios de pago (RF10): CRUD, aislamiento y conversión a gasto."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.core.exceptions import ConflictError, NotFoundError
from app.database.models.enums import ReminderStatus, TransactionType
from app.schemas.user import (
    CategoryCreate,
    ReminderCreate,
    ReminderPayment,
    ReminderUpdate,
    TransactionFilter,
)
from app.services.category_service import CategoryService
from app.services.reminder_service import ReminderService
from app.services.transaction_service import TransactionService


def _expense_category(session, user_id: int, name: str = "Servicios"):
    return next(
        category
        for category in CategoryService(session).list(user_id, kind=TransactionType.EXPENSE)
        if category.name == name
    )


def test_reminder_crud_and_status_labels(database, register_user) -> None:
    user = register_user()
    today = date.today()

    with database.session() as session:
        category = _expense_category(session, user.id)
        service = ReminderService(session)
        created = service.create(
            user.id,
            ReminderCreate(
                title="  Factura   del agua ",
                description="  Servicio mensual ",
                amount=Decimal("85000.50"),
                start_date=today,
                due_date=today + timedelta(days=15),
                category_id=category.id,
            ),
        )
        assert created.title == "Factura del agua"
        assert created.description == "Servicio mensual"
        assert created.amount == Decimal("85000.50")
        assert created.category_name == category.name
        assert created.status_label == "Pendiente"

        overdue = service.create(
            user.id,
            ReminderCreate(
                title="Arriendo vencido",
                due_date=today - timedelta(days=1),
            ),
        )
        assert overdue.status_label == "Vencido"
        assert overdue.is_overdue is True

        soon = service.create(
            user.id,
            ReminderCreate(title="Internet", due_date=today + timedelta(days=2)),
        )
        assert soon.status_label == "Por vencer"

        updated = service.update(
            user.id,
            created.id,
            ReminderUpdate(
                title="Factura del agua y alcantarillado",
                description=None,
                amount=None,
                start_date=None,
                due_date=today + timedelta(days=20),
                category_id=None,
            ),
        )
        assert updated.title == "Factura del agua y alcantarillado"
        assert updated.amount is None
        assert updated.category_id is None

        service.delete(user.id, overdue.id)
        remaining = [item.id for item in service.list(user.id)]
        assert overdue.id not in remaining
        assert created.id in remaining


def test_reminder_dates_and_amount_are_validated() -> None:
    with pytest.raises(ValidationError):
        ReminderCreate(
            title="Rango inválido",
            start_date=date(2026, 5, 10),
            due_date=date(2026, 5, 1),
        )
    with pytest.raises(ValidationError):
        ReminderCreate(title="Monto inválido", amount=Decimal("-1"), due_date=date.today())
    with pytest.raises(ValidationError):
        ReminderCreate(title="X", due_date=date.today())


def test_reminder_rejects_income_and_foreign_category(database, register_user) -> None:
    first = register_user(email="ana@example.com")
    second = register_user(full_name="Beto Ruiz", email="beto@example.com")

    with database.session() as session:
        income = next(
            category
            for category in CategoryService(session).list(first.id)
            if category.kind is TransactionType.INCOME
        )
        with pytest.raises(ConflictError):
            ReminderService(session).create(
                first.id,
                ReminderCreate(
                    title="Categoría incorrecta",
                    due_date=date.today(),
                    category_id=income.id,
                ),
            )

    with database.session() as session:
        foreign = _expense_category(session, second.id)
        with pytest.raises(NotFoundError):
            ReminderService(session).create(
                first.id,
                ReminderCreate(
                    title="Categoría ajena",
                    due_date=date.today(),
                    category_id=foreign.id,
                ),
            )


def test_mark_paid_creates_linked_expense_and_prevents_double_payment(
    database, register_user
) -> None:
    user = register_user()
    today = date.today()
    with database.session() as session:
        category = _expense_category(session, user.id)
        reminder = ReminderService(session).create(
            user.id,
            ReminderCreate(
                title="Recibo de luz",
                amount=Decimal("60000"),
                due_date=today,
                category_id=category.id,
            ),
        )

    with database.session() as session:
        paid = ReminderService(session).mark_paid(
            user.id,
            reminder.id,
            ReminderPayment(
                amount=Decimal("72500.75"),
                occurred_on=today,
                category_id=category.id,
            ),
        )
        assert paid.status is ReminderStatus.COMPLETED
        assert paid.status_label == "Pagado"
        assert paid.amount == Decimal("72500.75")
        assert paid.transaction_id is not None

    with database.session() as session:
        transactions = TransactionService(session).list(user.id, TransactionFilter())
        assert len(transactions) == 1
        assert transactions[0].id == paid.transaction_id
        assert transactions[0].kind is TransactionType.EXPENSE
        assert transactions[0].amount == Decimal("72500.75")
        assert transactions[0].description == "Pago: Recibo de luz"

    with database.session() as session:
        with pytest.raises(ConflictError):
            ReminderService(session).mark_paid(
                user.id,
                reminder.id,
                ReminderPayment(amount=Decimal("1000"), occurred_on=today),
            )
        with pytest.raises(ConflictError):
            ReminderService(session).update(
                user.id,
                reminder.id,
                ReminderUpdate(
                    title="Intento de edición",
                    due_date=today,
                ),
            )


def test_reminder_without_amount_requires_amount_when_paying(database, register_user) -> None:
    user = register_user()
    with database.session() as session:
        category = _expense_category(session, user.id)
        reminder = ReminderService(session).create(
            user.id,
            ReminderCreate(
                title="Compra sin recibo",
                due_date=date.today(),
                category_id=category.id,
            ),
        )
        assert reminder.amount is None

    with database.session() as session:
        paid = ReminderService(session).mark_paid(
            user.id,
            reminder.id,
            ReminderPayment(amount=Decimal("19999.99"), occurred_on=date.today()),
        )
        assert paid.amount == Decimal("19999.99")
        assert paid.transaction_id is not None


def test_reminders_are_isolated_between_users(database, register_user) -> None:
    ana = register_user(email="ana@example.com")
    beto = register_user(full_name="Beto Ruiz", email="beto@example.com")

    with database.session() as session:
        category = _expense_category(session, beto.id)
        beto_reminder = ReminderService(session).create(
            beto.id,
            ReminderCreate(
                title="Compromiso de Beto",
                due_date=date.today(),
                category_id=category.id,
            ),
        )

    with database.session() as session:
        service = ReminderService(session)
        assert service.list(ana.id) == []
        assert [item.id for item in service.list(beto.id)] == [beto_reminder.id]
        with pytest.raises(NotFoundError):
            service.update(
                ana.id,
                beto_reminder.id,
                ReminderUpdate(title="Secuestrado", due_date=date.today()),
            )
        with pytest.raises(NotFoundError):
            service.mark_paid(
                ana.id,
                beto_reminder.id,
                ReminderPayment(amount=Decimal("1"), occurred_on=date.today()),
            )
        with pytest.raises(NotFoundError):
            service.delete(ana.id, beto_reminder.id)

    with database.session() as session:
        still_there = ReminderService(session).list(beto.id)
        assert [item.title for item in still_there] == ["Compromiso de Beto"]


def test_deleting_paid_reminder_keeps_the_expense(database, register_user) -> None:
    user = register_user()
    with database.session() as session:
        category = _expense_category(session, user.id)
        reminder = ReminderService(session).create(
            user.id,
            ReminderCreate(
                title="Pago conservado",
                amount=Decimal("5000"),
                due_date=date.today(),
                category_id=category.id,
            ),
        )
        paid = ReminderService(session).mark_paid(
            user.id,
            reminder.id,
            ReminderPayment(amount=Decimal("5000"), occurred_on=date.today()),
        )
        transaction_id = paid.transaction_id

    with database.session() as session:
        ReminderService(session).delete(user.id, reminder.id)

    with database.session() as session:
        transactions = TransactionService(session).list(user.id)
        assert [item.id for item in transactions] == [transaction_id]
