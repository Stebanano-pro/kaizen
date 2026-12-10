"""Excepciones de dominio de Kaizen.

Las páginas capturan estas excepciones y muestran mensajes en español sin
exponer detalles internos de SQLAlchemy o de la base de datos.
"""

from __future__ import annotations


class KaizenError(Exception):
    """Error controlado de la aplicación."""

    default_message = "No se pudo completar la operación."

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)


class DataValidationError(KaizenError):
    default_message = "Los datos ingresados no son válidos."


class AuthenticationError(KaizenError):
    default_message = "Correo o contraseña incorrectos."


class ConflictError(KaizenError):
    default_message = "La operación entra en conflicto con datos existentes."


class NotFoundError(KaizenError):
    default_message = "El recurso solicitado no existe."


class PermissionDeniedError(KaizenError):
    default_message = "No tienes permiso para realizar esta operación."


class DatabaseUnavailableError(KaizenError):
    default_message = (
        "No se pudo conectar con la base de datos. "
        "Verifica la configuración de MySQL e intenta nuevamente."
    )
