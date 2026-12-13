from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.database.models.enums import TransactionType
from app.schemas.user import (
    CategoryCreate,
    PasswordChange,
    TransactionCreate,
    TransactionFilter,
    UserCreate,
)


def test_user_normalizes_name_and_email() -> None:
    payload = UserCreate(
        full_name="  Ana   María  Pérez ",
        email="  ANA@Example.COM ",
        password="Clave1234",
        accept_privacy_policy=True,
    )
    assert payload.full_name == "Ana María Pérez"
    assert payload.email == "ana@example.com"
    assert payload.accept_privacy_policy is True


def test_user_must_accept_privacy_policy() -> None:
    with pytest.raises(ValidationError, match="política de tratamiento de datos"):
        UserCreate(
            full_name="Ana Pérez",
            email="ana@example.com",
            password="Clave1234",
            accept_privacy_policy=False,
        )


@pytest.mark.parametrize(
    "password",
    [
        "Corta1",
        "sinnumero",
        "12345678",
    ],
)
def test_weak_passwords_are_rejected(password: str) -> None:
    with pytest.raises(ValidationError):
        UserCreate(
            full_name="Ana Pérez",
            email="ana@example.com",
            password=password,
            accept_privacy_policy=True,
        )


def test_invalid_email_is_rejected() -> None:
    with pytest.raises(ValidationError):
        UserCreate(
            full_name="Ana Pérez",
            email="no-es-correo",
            password="Clave1234",
            accept_privacy_policy=True,
        )


def test_category_normalization() -> None:
    category = CategoryCreate(
        name="  Gastos   del   hogar ",
        kind=TransactionType.EXPENSE,
        description="  Servicios   y arriendo ",
    )
    assert category.name == "Gastos del hogar"
    assert category.description == "Servicios y arriendo"
    assert CategoryCreate(
        name="Otros", kind=TransactionType.EXPENSE, description="   "
    ).description is None


def test_transaction_accepts_valid_values_and_quantizes() -> None:
    payload = TransactionCreate(
        category_id=1,
        amount="1250.5",
        occurred_on=date.today().isoformat(),
        description="  Mercado   semanal ",
        kind=TransactionType.EXPENSE,
    )
    assert payload.amount == Decimal("1250.50")
    assert payload.description == "Mercado semanal"
    assert payload.occurred_on == date.today()


@pytest.mark.parametrize("amount", ["0", "-1", "0.001", "999999999999999.00"])
def test_invalid_amounts_are_rejected(amount: str) -> None:
    with pytest.raises(ValidationError):
        TransactionCreate(
            category_id=1,
            amount=amount,
            occurred_on=date.today(),
            description="Prueba",
        )


def test_future_transaction_is_rejected() -> None:
    with pytest.raises(ValidationError):
        TransactionCreate(
            category_id=1,
            amount="10.00",
            occurred_on=date.today() + timedelta(days=1),
            description="Futuro",
        )


def test_transaction_requires_description() -> None:
    with pytest.raises(ValidationError):
        TransactionCreate(
            category_id=1,
            amount="10.00",
            occurred_on=date.today(),
            description="   ",
        )


def test_filter_rejects_inverted_range() -> None:
    with pytest.raises(ValidationError):
        TransactionFilter(
            start_date="2026-12-31",
            end_date="2026-12-01",
        )


def test_filter_parses_dates_and_kind() -> None:
    filters = TransactionFilter(
        start_date="2026-01-01",
        end_date="2026-01-31",
        kind="expense",
        limit=20,
    )
    assert filters.start_date == date(2026, 1, 1)
    assert filters.end_date == date(2026, 1, 31)
    assert filters.kind == TransactionType.EXPENSE


def test_password_change_requires_matching_new_values() -> None:
    with pytest.raises(ValidationError):
        PasswordChange(
            current_password="Actual123",
            new_password="Nueva1234",
            confirm_password="Distinta1234",
        )

    with pytest.raises(ValidationError):
        PasswordChange(
            current_password="Actual123",
            new_password="Actual123",
            confirm_password="Actual123",
        )
