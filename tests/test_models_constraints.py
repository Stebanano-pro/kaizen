"""Restricciones que deben existir también en la base de datos.

Los servicios validan antes de escribir, pero la base de datos es la última
línea de defensa. Estas pruebas insertan datos inválidos directamente para
comprobar que MySQL (y SQLite de pruebas) los rechazan.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.database.models import Category, Transaction, User
from app.database.models.enums import TransactionType


def test_email_must_be_unique(database) -> None:
    with pytest.raises(IntegrityError):
        with database.session() as session:
            session.add_all(
                [
                    User(full_name="Ana", email="ana@example.com", password_hash="hash"),
                    User(full_name="Otra Ana", email="ana@example.com", password_hash="hash"),
                ]
            )
            session.flush()


def test_amount_must_be_positive(database, register_user) -> None:
    user = register_user()
    with pytest.raises(IntegrityError):
        with database.session() as session:
            category = session.query(Category).filter_by(user_id=user.id).first()
            assert category is not None
            session.add(
                Transaction(
                    user_id=user.id,
                    category_id=category.id,
                    amount=Decimal("-100.00"),
                    occurred_on=date.today(),
                    description="Monto inválido",
                )
            )
            session.flush()


def test_duplicate_category_name_and_kind_per_user_is_rejected(
    database, register_user
) -> None:
    user = register_user()
    with pytest.raises(IntegrityError):
        with database.session() as session:
            category = session.query(Category).filter_by(user_id=user.id).first()
            assert category is not None
            session.add(
                Category(
                    user_id=user.id,
                    name=category.name,
                    kind=category.kind,
                    description=None,
                )
            )
            session.flush()


def test_invalid_category_kind_is_rejected_by_check_constraint(
    database, register_user
) -> None:
    user = register_user()
    with pytest.raises(IntegrityError):
        with database.session() as session:
            session.execute(
                text(
                    "INSERT INTO categories (user_id, name, kind, description, created_at) "
                    "VALUES (:user_id, :name, :kind, NULL, :created_at)"
                ),
                {
                    "user_id": user.id,
                    "name": "Categoría imposible",
                    "kind": "transfer",
                    "created_at": "2026-01-01 00:00:00",
                },
            )
            session.flush()


def test_transaction_requires_an_existing_category(database, register_user) -> None:
    user = register_user()
    with pytest.raises(IntegrityError):
        with database.session() as session:
            session.add(
                Transaction(
                    user_id=user.id,
                    category_id=999999,
                    amount=Decimal("100.00"),
                    occurred_on=date.today(),
                    description="Sin categoría",
                )
            )
            session.flush()


def test_category_kind_roundtrip_is_enum(database, register_user) -> None:
    user = register_user()
    with database.session() as session:
        category = session.query(Category).filter_by(user_id=user.id).first()
        assert category is not None
        assert category.kind is TransactionType.INCOME or category.kind is TransactionType.EXPENSE
        assert isinstance(category.kind, TransactionType)
