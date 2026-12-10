"""Gestión de la sesión de usuario en NiceGUI.

Solo se guarda el identificador interno del usuario. NiceGUI firma el
almacenamiento con ``KAIZEN_SECRET_KEY``; no se guardan contraseñas ni tokens.
"""

from __future__ import annotations

from typing import Any

from nicegui import app
from sqlalchemy.orm import Session

from app.repositories.user_repository import UserRepository
from app.services.dto import UserDTO

SESSION_USER_ID = "kaizen_user_id"


def set_session_user(user_id: int) -> None:
    """Asocia el usuario autenticado con la sesión del navegador."""
    app.storage.user[SESSION_USER_ID] = int(user_id)


def clear_session() -> None:
    """Elimina el identificador de usuario y los datos de sesión de NiceGUI."""
    try:
        app.storage.user.pop(SESSION_USER_ID, None)
        app.storage.user.clear()
    except (RuntimeError, AttributeError):
        # Fuera de una petición HTTP no existe almacenamiento de usuario.
        return


def get_session_user_id() -> int | None:
    """Lee el identificador de sesión validando que sea un entero positivo."""
    try:
        raw: Any = app.storage.user.get(SESSION_USER_ID)
    except (RuntimeError, AttributeError):
        return None
    if isinstance(raw, bool):
        return None
    try:
        user_id = int(raw)
    except (TypeError, ValueError):
        return None
    return user_id if user_id > 0 else None


def resolve_authenticated_user(session: Session, user_id: int | None) -> UserDTO | None:
    """Resuelve un usuario activo a partir de su id, sin confiar en el cliente."""
    if user_id is None:
        return None
    user = UserRepository(session).get_by_id(user_id)
    if user is None or not user.is_active:
        return None
    return UserDTO.from_entity(user)


def require_authenticated(session: Session) -> UserDTO | None:
    """Devuelve el usuario autenticado o ``None`` si la sesión no es válida."""
    user_id = get_session_user_id()
    user = resolve_authenticated_user(session, user_id)
    if user is None and user_id is not None:
        clear_session()
    return user


__all__ = [
    "SESSION_USER_ID",
    "clear_session",
    "get_session_user_id",
    "require_authenticated",
    "resolve_authenticated_user",
    "set_session_user",
]
