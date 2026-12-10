"""Servicio de registro, autenticación y perfil."""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError, ConflictError, DataValidationError
from app.core.security import (
    dummy_password_hash,
    hash_password,
    needs_rehash,
    verify_password,
)
from app.repositories.category_repository import CategoryRepository
from app.repositories.user_repository import UserRepository
from app.schemas.user import PasswordChange, ProfileUpdate, UserCreate
from app.services.defaults import DEFAULT_CATEGORIES
from app.services.dto import UserDTO
from app.utils.logging import get_logger

logger = get_logger(__name__)


class AuthService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.users = UserRepository(session)
        self.categories = CategoryRepository(session)

    def register(self, payload: UserCreate) -> UserDTO:
        email = payload.email.strip().lower()
        if self.users.email_in_use(email):
            raise ConflictError("El correo electrónico ya está registrado.")

        try:
            user = self.users.add(
                full_name=payload.full_name,
                email=email,
                password_hash=hash_password(payload.password),
            )
            for name, kind, description in DEFAULT_CATEGORIES:
                self.categories.add(
                    user_id=user.id,
                    name=name,
                    kind=kind,
                    description=description,
                )
        except IntegrityError as exc:
            raise ConflictError("El correo electrónico ya está registrado.") from exc

        logger.info("Usuario registrado (id=%s)", user.id)
        return UserDTO.from_entity(user)

    def authenticate(self, email: str, password: str) -> UserDTO:
        user = self.users.get_by_email(email)
        if user is None:
            # Verificación de relleno para reducir diferencias de tiempo.
            verify_password(password, dummy_password_hash())
            logger.warning("Inicio de sesión fallido: credenciales no válidas")
            raise AuthenticationError()

        if not verify_password(password, user.password_hash):
            logger.warning("Inicio de sesión fallido para usuario id=%s", user.id)
            raise AuthenticationError()

        if not user.is_active:
            logger.warning("Inicio de sesión rechazado: cuenta inactiva id=%s", user.id)
            raise AuthenticationError("La cuenta está desactivada.")

        if needs_rehash(user.password_hash):
            self.users.update_password_hash(user, hash_password(password))

        logger.info("Inicio de sesión correcto para usuario id=%s", user.id)
        return UserDTO.from_entity(user)

    def get_active_user(self, user_id: int) -> UserDTO | None:
        user = self.users.get_by_id(user_id)
        if user is None or not user.is_active:
            return None
        return UserDTO.from_entity(user)

    def update_profile(self, user_id: int, payload: ProfileUpdate) -> UserDTO:
        user = self.users.get_by_id(user_id)
        if user is None:
            raise DataValidationError("No se encontró la cuenta del usuario.")

        email = payload.email.strip().lower()
        if self.users.email_in_use(email, exclude_user_id=user_id):
            raise ConflictError("Ese correo electrónico ya está asociado a otra cuenta.")

        try:
            user.full_name = payload.full_name
            user.email = email
            self.session.flush()
        except IntegrityError as exc:
            raise ConflictError("Ese correo electrónico ya está asociado a otra cuenta.") from exc

        logger.info("Perfil actualizado para usuario id=%s", user_id)
        return UserDTO.from_entity(user)

    def change_password(self, user_id: int, payload: PasswordChange) -> None:
        user = self.users.get_by_id(user_id)
        if user is None:
            raise DataValidationError("No se encontró la cuenta del usuario.")
        if not verify_password(payload.current_password, user.password_hash):
            raise AuthenticationError("La contraseña actual no es correcta.")
        self.users.update_password_hash(user, hash_password(payload.new_password))
        logger.info("Contraseña actualizada para usuario id=%s", user_id)


__all__ = ["AuthService"]
