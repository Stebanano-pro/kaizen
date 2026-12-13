"""Página de registro de nuevas cuentas."""

from __future__ import annotations

from nicegui import ui
from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.core.auth import get_session_user_id
from app.core.exceptions import ConflictError
from app.database.connection import get_database
from app.legal import PRIVACY_POLICY_PATH
from app.schemas.user import UserCreate
from app.services.auth_service import AuthService
from app.ui.auth_layout import render_auth_shell
from app.ui.components.feedback import clear_error, error_label, show_error
from app.utils.logging import get_logger
from app.utils.validation import first_validation_message

logger = get_logger(__name__)


@ui.page("/register", title="Crear cuenta · Kaizen")
def register_page() -> None:
    if get_session_user_id() is not None:
        ui.navigate.to("/dashboard")
        return

    form = render_auth_shell(
        title="Crea tu cuenta",
        subtitle="Empieza con una base ordenada. Solo necesitas tu nombre, correo y una contraseña segura.",
    )

    with form:
        full_name = (
            ui.input("Nombre completo", placeholder="Nombre y apellido")
            .props("outlined dense autocomplete=name")
            .classes("kz-field w-full")
        )
        email = (
            ui.input("Correo electrónico", placeholder="nombre@correo.com")
            .props("outlined dense type=email autocomplete=email")
            .classes("kz-field w-full")
        )
        password = (
            ui.input("Contraseña", password=True, password_toggle_button=True)
            .props("outlined dense autocomplete=new-password")
            .classes("kz-field w-full")
        )
        confirm = (
            ui.input("Confirmar contraseña", password=True, password_toggle_button=True)
            .props("outlined dense autocomplete=new-password")
            .classes("kz-field w-full")
        )
        ui.label(
            "Mínimo 8 caracteres, con al menos una letra y un número."
        ).classes("kz-help")

        privacy_consent = ui.checkbox(
            "Acepto los términos y autorizo el tratamiento de mi nombre, correo "
            "electrónico y datos financieros según la política de tratamiento de "
            "datos personales."
        ).props("dense").classes("kz-consent")
        with ui.row().classes("kz-consent-link-row"):
            ui.label("Consulta la").classes("kz-help")
            ui.link(
                "política de tratamiento de datos personales",
                PRIVACY_POLICY_PATH,
            ).classes("kz-auth-link")
            ui.label("· Ley 1581 de 2012").classes("kz-help")

        error = error_label()

        def do_register() -> None:
            clear_error(error)
            if (password.value or "") != (confirm.value or ""):
                show_error(error, "Las contraseñas no coinciden.")
                return
            if not privacy_consent.value:
                show_error(
                    error,
                    "Debes aceptar los términos y la política de tratamiento de "
                    "datos personales para crear tu cuenta.",
                )
                return
            try:
                payload = UserCreate(
                    full_name=full_name.value or "",
                    email=email.value or "",
                    password=password.value or "",
                    accept_privacy_policy=bool(privacy_consent.value),
                )
            except PydanticValidationError as exc:
                show_error(error, first_validation_message(exc))
                return

            try:
                with get_database().session() as session:
                    AuthService(session).register(payload)
            except ConflictError as exc:
                show_error(error, exc.message)
                return
            except SQLAlchemyError:
                logger.exception("Fallo de MySQL durante el registro")
                show_error(
                    error,
                    "No se pudo conectar con la base de datos. "
                    "Verifica que MySQL esté activo e intenta nuevamente.",
                )
                return
            except Exception:
                logger.exception("Error inesperado durante el registro")
                show_error(error, "No se pudo crear la cuenta. Intenta nuevamente.")
                return

            ui.navigate.to("/login?registrado=1")

        confirm.on("keydown.enter", do_register)
        ui.button("Crear cuenta", on_click=do_register).props(
            "unelevated no-caps size=lg"
        ).classes("w-full").style("height: 46px; margin-top: 2px; font-weight: 600;")

        with ui.element("div").classes("kz-auth-footer"):
            ui.label("¿Ya tienes cuenta?").style("display: inline; margin-right: 4px")
            ui.link("Iniciar sesión", "/login").classes("kz-auth-link")

        ui.label(
            "Al crear la cuenta se generan categorías iniciales editables. "
            "No se registran movimientos ni montos de ejemplo."
        ).classes("kz-auth-legal")


__all__ = ["register_page"]
