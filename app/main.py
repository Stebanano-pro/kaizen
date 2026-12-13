"""Punto de entrada de Kaizen.

Ejecutar desde la raíz del proyecto:
    .\\.venv\\Scripts\\python.exe -m app.main
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from nicegui import app, ui
from pydantic import ValidationError as PydanticValidationError

from app import __version__
from app.config import Settings, get_settings
from app.core.exceptions import DatabaseUnavailableError
from app.database.connection import get_database
from app.ui.components.feedback import generic_error_screen
from app.ui.page import index_page  # noqa: F401  (registra la ruta raíz)
from app.ui.pages import (  # noqa: F401  (registra todas las rutas)
    categories,
    dashboard,
    login,
    logout,
    privacy,
    profile,
    register,
    reminders,
    reports,
    savings_goals,
    transactions,
)
from app.ui.theme import apply_theme
from app.utils.logging import configure_logging, get_logger

logger = get_logger(__name__)

FAVICON = Path(__file__).parent / "ui" / "static" / "favicon.svg"


def _handle_page_exception(exception: Exception) -> None:
    logger.error("Excepción no controlada en una página (%s)", type(exception).__name__)
    if get_settings().debug:
        logger.exception(exception)
    apply_theme()
    generic_error_screen()


def _handle_exception(exception: Exception) -> None:
    logger.error("Excepción no controlada en un evento (%s)", type(exception).__name__)
    if get_settings().debug:
        logger.exception(exception)
    try:
        ui.notify(
            "Ocurrió un error inesperado. Intenta nuevamente.",
            type="negative",
        )
    except Exception:  # pragma: no cover - la notificación es best-effort
        pass


def _check_database() -> None:
    try:
        get_database().check_connection()
        logger.info("Conexión con la base de datos verificada correctamente.")
    except DatabaseUnavailableError:
        logger.critical(
            "La base de datos configurada no está disponible. La interfaz mostrará "
            "un error de conexión hasta que se corrija KAIZEN_DATABASE_URL y el "
            "servidor MySQL esté activo."
        )
    except Exception:  # pragma: no cover - diagnóstico de arranque
        logger.exception("Error inesperado al verificar la conexión con MySQL")


def _dispose_database() -> None:
    try:
        get_database().dispose()
    except Exception:  # pragma: no cover
        pass


def _load_settings() -> Settings | None:
    try:
        return get_settings()
    except PydanticValidationError as exc:
        print("Kaizen no pudo iniciar: configuración incompleta.", file=sys.stderr)
        for error in exc.errors():
            field = ".".join(str(part) for part in error.get("loc", ()))
            print(f"  - {field}: {error.get('msg')}", file=sys.stderr)
        print(
            "Copia .env.example como .env y completa KAIZEN_SECRET_KEY y "
            "KAIZEN_DATABASE_URL.",
            file=sys.stderr,
        )
        return None


def run() -> None:
    settings = _load_settings()
    if settings is None:
        raise SystemExit(1)

    configure_logging(settings.log_level)
    logger.info("Iniciando %s %s (%s)", settings.app_name, __version__, settings.environment)
    app.on_page_exception(_handle_page_exception)
    app.on_exception(_handle_exception)
    app.on_startup(_check_database)
    app.on_shutdown(_dispose_database)

    ui.run(
        host=settings.host,
        port=settings.port,
        title="Kaizen · Finanzas personales",
        favicon=FAVICON,
        dark=False,
        language="es",
        storage_secret=settings.secret_key.get_secret_value(),
        session_middleware_kwargs={
            "https_only": settings.session_https_only,
            "same_site": "lax",
        },
        show=settings.show_browser,
        reload=False,
        show_welcome_message=False,
        uvicorn_logging_level="info",
    )


if __name__ in {"__main__", "__mp_main__"}:
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    run()
