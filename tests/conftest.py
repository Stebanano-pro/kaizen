"""Configuración común de pruebas.

Las pruebas unitarias y de integración de esta suite usan SQLite en un archivo
temporal para no depender de MySQL. La aplicación se ejecuta con MySQL; esta
sustitución existe únicamente dentro de pytest y está documentada en README.
"""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

import pytest

os.environ.setdefault("KAIZEN_ENVIRONMENT", "testing")
os.environ.setdefault(
    "KAIZEN_SECRET_KEY",
    "test-only-secret-key-with-more-than-32-characters-0123456789",
)
os.environ.setdefault("KAIZEN_DATABASE_URL", "sqlite+pysqlite:///:memory:")

from app.database.base import Base  # noqa: E402
from app.database.connection import Database  # noqa: E402
from app.database.models import User  # noqa: E402
from app.schemas.user import UserCreate  # noqa: E402
from app.services.auth_service import AuthService  # noqa: E402
from app.services.dto import UserDTO  # noqa: E402


@pytest.fixture
def database(tmp_path: Path) -> Database:
    db = Database(f"sqlite+pysqlite:///{tmp_path / 'kaizen_test.db'}")
    Base.metadata.create_all(db.engine)
    try:
        yield db
    finally:
        db.dispose()


@pytest.fixture
def register_user(database: Database) -> Callable[..., UserDTO]:
    def _register(
        *,
        full_name: str = "Ana Pérez",
        email: str = "ana@example.com",
        password: str = "Clave1234",
    ) -> UserDTO:
        with database.session() as session:
            return AuthService(session).register(
                UserCreate(
                    full_name=full_name,
                    email=email,
                    password=password,
                    accept_privacy_policy=True,
                )
            )

    return _register


@pytest.fixture
def user_entity(database: Database, register_user: Callable[..., UserDTO]) -> User:
    """Entidad ORM para pruebas que necesitan manipular estado interno."""
    dto = register_user()
    with database.session() as session:
        user = session.get(User, dto.id)
        assert user is not None
        session.expunge(user)
        return user
