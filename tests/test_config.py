from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.config import Settings, get_settings


def make_settings(**overrides) -> Settings:
    values = {
        "secret_key": "clave-de-prueba-con-mas-de-treinta-y-dos-caracteres",
        "database_url": "mysql+pymysql://kaizen_app:secreto@127.0.0.1:3306/kaizen?charset=utf8mb4",
        "environment": "development",
    }
    values.update(overrides)
    return Settings(_env_file=None, **values)


def test_valid_configuration() -> None:
    settings = make_settings()
    assert settings.app_name == "Kaizen"
    assert settings.database_name() == "kaizen"
    assert settings.environment == "development"


def test_short_secret_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_settings(secret_key="corta")


def test_placeholder_secret_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_settings(secret_key="cambia-esto-por-una-clave-larga-aleatoria-de-32-o-mas")


def test_sqlite_is_rejected_in_development() -> None:
    with pytest.raises(ValidationError):
        make_settings(database_url="sqlite+pysqlite:///kaizen.db", environment="development")


def test_sqlite_is_allowed_only_in_testing() -> None:
    settings = make_settings(database_url="sqlite+pysqlite:///:memory:", environment="testing")
    assert settings.database_dsn.startswith("sqlite")
    with pytest.raises(ValidationError):
        make_settings(database_url="sqlite+pysqlite:///:memory:", environment="production")


def test_production_requires_secure_cookie() -> None:
    with pytest.raises(ValidationError):
        make_settings(environment="production", session_https_only=False)
    settings = make_settings(environment="production", session_https_only=True)
    assert settings.session_https_only is True


def test_password_is_hidden_in_safe_url() -> None:
    settings = make_settings(
        database_url="mysql+pymysql://kaizen_app:clave-super-secreta@dbhost:3306/kaizen"
    )
    safe = settings.safe_database_url()
    assert "clave-super-secreta" not in safe
    assert "***" in safe
    assert "kaizen_app" in safe


def test_get_settings_uses_environment(monkeypatch) -> None:
    get_settings.cache_clear()
    monkeypatch.setenv("KAIZEN_ENVIRONMENT", "testing")
    monkeypatch.setenv(
        "KAIZEN_SECRET_KEY",
        "otra-clave-de-prueba-con-mas-de-treinta-y-dos-caracteres",
    )
    monkeypatch.setenv("KAIZEN_DATABASE_URL", "sqlite+pysqlite:///:memory:")
    settings = get_settings()
    assert settings.environment == "testing"
    get_settings.cache_clear()
