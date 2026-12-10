"""Fábrica de páginas privadas y protección de sesión."""

from __future__ import annotations

from collections.abc import Callable

from nicegui import ui
from sqlalchemy.exc import SQLAlchemyError

from app.core.auth import get_session_user_id, require_authenticated
from app.database.connection import get_database
from app.services.dto import UserDTO
from app.ui.components.feedback import database_error_screen, generic_error_screen
from app.ui.layout import render_shell
from app.ui.theme import apply_theme
from app.utils.logging import get_logger

logger = get_logger(__name__)


def authenticated_page(*, path: str, title: str, active: str):
    """Registra una página que exige sesión válida y usa el layout privado."""

    def decorator(render: Callable[[UserDTO], None]) -> Callable[[], None]:
        @ui.page(path, title=f"{title} · Kaizen")
        def page() -> None:
            apply_theme()
            try:
                with get_database().session() as session:
                    user = require_authenticated(session)
            except SQLAlchemyError:
                logger.exception("No fue posible validar la sesión contra MySQL")
                database_error_screen()
                return
            except Exception:
                logger.exception("Error inesperado al validar la sesión")
                generic_error_screen()
                return

            if user is None:
                ui.navigate.to("/login")
                return

            try:
                content = render_shell(user, active=active, page_title=title)
                with content:
                    render(user)
            except SQLAlchemyError:
                logger.exception("Error de base de datos al renderizar %s", path)
                with content:
                    database_error_screen()
            except Exception:
                logger.exception("Error al renderizar la página %s", path)
                with content:
                    generic_error_screen()

        return page

    return decorator


@ui.page("/")
def index_page() -> None:
    apply_theme()
    ui.navigate.to("/dashboard" if get_session_user_id() else "/login")


__all__ = ["authenticated_page", "index_page"]
