"""Conexión e infraestructura transaccional de SQLAlchemy.

La aplicación de producción usa MySQL mediante PyMySQL. Las pruebas crean
instancias de ``Database`` con SQLite en un archivo temporal; esto no cambia
la persistencia configurada para la aplicación.
"""

from __future__ import annotations

from contextlib import contextmanager
from functools import lru_cache
from typing import Iterator

from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import get_settings
from app.core.exceptions import DatabaseUnavailableError
from app.utils.logging import get_logger

logger = get_logger(__name__)


def _is_sqlite(url: str) -> bool:
    return url.startswith("sqlite")


def create_engine_from_url(url: str, *, echo: bool = False, **kwargs) -> Engine:
    """Crea un Engine con opciones adecuadas para MySQL o SQLite de pruebas."""
    if _is_sqlite(url):
        connect_args = kwargs.pop("connect_args", {"check_same_thread": False})
        if ":memory:" in url or url.rstrip("/").endswith("sqlite:"):
            kwargs.setdefault("poolclass", StaticPool)
        engine = create_engine(url, echo=echo, connect_args=connect_args, **kwargs)
    else:
        kwargs.setdefault("pool_pre_ping", True)
        kwargs.setdefault("pool_recycle", 3600)
        kwargs.setdefault("pool_size", 5)
        kwargs.setdefault("max_overflow", 10)
        engine = create_engine(url, echo=echo, **kwargs)

    if _is_sqlite(url):
        @event.listens_for(engine, "connect")
        def _enable_sqlite_foreign_keys(dbapi_connection, _connection_record):  # type: ignore[no-untyped-def]
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


class Database:
    """Fábrica de sesiones y unidad de trabajo por operación."""

    def __init__(self, url: str, *, echo: bool = False, **engine_kwargs) -> None:
        self.url = url
        self.engine = create_engine_from_url(url, echo=echo, **engine_kwargs)
        self.session_factory = sessionmaker(
            bind=self.engine,
            autoflush=False,
            expire_on_commit=False,
            class_=Session,
        )

    @contextmanager
    def session(self) -> Iterator[Session]:
        """Sesión con commit automático y rollback ante cualquier excepción."""
        session = self.session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def check_connection(self) -> None:
        try:
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
        except (OperationalError, SQLAlchemyError) as exc:
            raise DatabaseUnavailableError() from exc

    def dispose(self) -> None:
        self.engine.dispose()


@lru_cache(maxsize=1)
def get_database() -> Database:
    """Instancia perezosa; no se conecta hasta la primera consulta."""
    settings = get_settings()
    logger.info("Base de datos configurada: %s", settings.safe_database_url())
    return Database(settings.database_dsn, echo=settings.db_echo)


def reset_database_cache() -> None:
    """Limpia la instancia global (útil en pruebas y recargas)."""
    get_database.cache_clear()


__all__ = [
    "Database",
    "create_engine_from_url",
    "get_database",
    "reset_database_cache",
]
