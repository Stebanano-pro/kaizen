"""Página de inicio de sesión."""

from __future__ import annotations

from nicegui import ui
from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.core.auth import get_session_user_id, set_session_user
from app.core.exceptions import AuthenticationError
from app.core.login_throttle import login_throttle
from app.database.connection import get_database
from app.schemas.user import UserLogin
from app.services.auth_service import AuthService
from app.ui.auth_layout import render_auth_shell
from app.ui.components.feedback import clear_error, error_label, show_error
from app.utils.logging import get_logger
from app.utils.validation import first_validation_message

logger = get_logger(__name__)


@ui.page("/login", title="Iniciar sesión · Kaizen")
def login_page() -> None:
    if get_session_user_id() is not None:
        ui.navigate.to("/dashboard")
        return

    form = render_auth_shell(
        title="Bienvenido de nuevo",
        subtitle="Ingresa con tu cuenta para continuar construyendo claridad financiera.",
    )

    request = ui.context.client.request
    just_registered = bool(
        request is not None and request.query_params.get("registrado") == "1"
    )
    password_changed = bool(
        request is not None and request.query_params.get("clave") == "actualizada"
    )
    account_deleted = bool(
        request is not None and request.query_params.get("cuenta") == "eliminada"
    )

    with form:
        if just_registered:
            ui.label(
                "Tu cuenta fue creada correctamente. Ya puedes iniciar sesión."
            ).classes("kz-banner-success")
        elif password_changed:
            ui.label(
                "Tu contraseña fue actualizada. Inicia sesión con tu nueva clave."
            ).classes("kz-banner-success")
        elif account_deleted:
            ui.label(
                "Tu cuenta y tus datos fueron eliminados correctamente."
            ).classes("kz-banner-success")

        email = (
            ui.input("Correo electrónico", placeholder="nombre@correo.com")
            .props("outlined dense type=email autocomplete=email")
            .classes("kz-field w-full")
        )
        password = (
            ui.input("Contraseña", password=True, password_toggle_button=True)
            .props("outlined dense autocomplete=current-password")
            .classes("kz-field w-full")
        )
        error = error_label()

        def do_login() -> None:
            clear_error(error)
            try:
                payload = UserLogin(email=email.value or "", password=password.value or "")
            except PydanticValidationError as exc:
                show_error(error, first_validation_message(exc))
                return

            if login_throttle.is_locked(payload.email):
                minutes = max(1, (login_throttle.retry_after_seconds(payload.email) + 59) // 60)
                show_error(
                    error,
                    f"Demasiados intentos fallidos. Espera {minutes} minuto(s) "
                    "antes de volver a intentar.",
                )
                return

            try:
                with get_database().session() as session:
                    user = AuthService(session).authenticate(payload.email, payload.password)
            except AuthenticationError as exc:
                login_throttle.register_failure(payload.email)
                show_error(error, exc.message)
                return
            except SQLAlchemyError:
                logger.exception("Fallo de MySQL durante el inicio de sesión")
                show_error(
                    error,
                    "No se pudo conectar con la base de datos. "
                    "Verifica que MySQL esté activo e intenta nuevamente.",
                )
                return
            except Exception:
                logger.exception("Error inesperado durante el inicio de sesión")
                show_error(error, "No se pudo iniciar sesión. Intenta nuevamente.")
                return

            set_session_user(user.id)
            login_throttle.reset(payload.email)
            ui.notify(f"Bienvenido, {user.full_name.split()[0]}.", type="positive")
            ui.navigate.to("/dashboard")

        password.on("keydown.enter", do_login)
        ui.button("Iniciar sesión", on_click=do_login).props(
            "unelevated no-caps size=lg"
        ).classes("w-full").style("height: 46px; margin-top: 2px; font-weight: 600;")

        with ui.element("div").classes("kz-auth-footer"):
            ui.label("¿Aún no tienes cuenta?").style("display: inline; margin-right: 4px")
            ui.link("Crear una cuenta", "/register").classes("kz-auth-link")

        ui.label(
            "Kaizen no solicita datos bancarios ni procesa pagos. "
            "Tus movimientos se registran manualmente."
        ).classes("kz-auth-legal")


__all__ = ["login_page"]
