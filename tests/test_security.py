from __future__ import annotations

import logging

from app.core.security import (
    dummy_password_hash,
    hash_password,
    needs_rehash,
    verify_password,
)
from app.utils.logging import SensitiveDataFilter


def test_hash_is_not_plaintext_and_verifies() -> None:
    password = "ClaveSegura123"
    password_hash = hash_password(password)
    assert password_hash != password
    assert password not in password_hash
    assert password_hash.startswith("$argon2id$")
    assert verify_password(password, password_hash) is True
    assert verify_password("OtraClave123", password_hash) is False


def test_same_password_generates_different_salts() -> None:
    first = hash_password("ClaveSegura123")
    second = hash_password("ClaveSegura123")
    assert first != second
    assert verify_password("ClaveSegura123", first)
    assert verify_password("ClaveSegura123", second)


def test_invalid_or_empty_hash_does_not_raise() -> None:
    assert verify_password("ClaveSegura123", "") is False
    assert verify_password("ClaveSegura123", "no-es-un-hash") is False
    assert verify_password("", "$argon2id$invalido") is False


def test_needs_rehash_for_invalid_hash() -> None:
    assert needs_rehash("") is True
    assert needs_rehash("texto-invalido") is True
    assert needs_rehash(hash_password("ClaveSegura123")) is False


def test_dummy_hash_is_stable_and_verifiable() -> None:
    first = dummy_password_hash()
    second = dummy_password_hash()
    assert first == second
    assert verify_password("kaizen-timing-dummy-password-not-a-real-credential", first)


def test_sensitive_log_filter_redacts_credentials() -> None:
    record = logging.LogRecord(
        "kaizen.test",
        logging.ERROR,
        __file__,
        1,
        "fallo con password=%s y hash %s",
        ("clave-real", "password_hash"),
        None,
    )
    assert SensitiveDataFilter().filter(record) is True
    assert "clave-real" not in record.getMessage()
    assert "password" not in record.getMessage().lower()
    assert "omitido" in record.getMessage()


def test_sensitive_log_filter_keeps_normal_messages() -> None:
    record = logging.LogRecord(
        "kaizen.test",
        logging.INFO,
        __file__,
        1,
        "Movimiento creado (id=%s)",
        (7,),
        None,
    )
    assert SensitiveDataFilter().filter(record) is True
    assert record.getMessage() == "Movimiento creado (id=7)"
