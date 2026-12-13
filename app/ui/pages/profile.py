"""Perfil de usuario, actualización de datos y cambio de contraseña."""

from __future__ import annotations

from nicegui import ui
from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.core.auth import clear_session
from app.core.exceptions import AuthenticationError, ConflictError, DataValidationError
from app.database.connection import get_database
from app.schemas.user import PasswordChange, ProfileUpdate
from app.services.auth_service import AuthService
from app.services.dto import UserDTO
from app.ui.components.cards import info_row, page_header
from app.ui.components.feedback import clear_error, error_label, show_error
from app.ui.page import authenticated_page
from app.utils.formatting import format_date
from app.utils.logging import get_logger
from app.utils.validation import first_validation_message

logger = get_logger(__name__)


@authenticated_page(path="/profile", title="Perfil", active="profile")
def profile_page(user: UserDTO) -> None:
    actions = page_header(
        eyebrow="Cuenta",
        title="Perfil",
        subtitle=(
            "Actualiza tus datos de acceso y revisa el estado de tu cuenta. "
            "Las contraseñas se almacenan únicamente como hash Argon2id."
        ),
    )
    with actions:
        ui.label("Sesión activa").classes("kz-badge kz-badge-income")

    request = ui.context.client.request
    if request is not None and request.query_params.get("actualizado") == "1":
        ui.label("Tus datos se actualizaron correctamente.").classes(
            "kz-banner-success w-full"
        )

    with ui.element("div").classes("kz-profile-grid"):
        with ui.element("div").classes("kz-card kz-card-pad"):
            ui.label("Datos de la cuenta").classes("kz-card-title")
            ui.label(
                "El correo se usa para iniciar sesión. Si lo cambias, úsalo en tu próximo acceso."
            ).classes("kz-card-caption").style("margin-bottom: 18px")

            with ui.element("div").classes("kz-form"):
                full_name = (
                    ui.input("Nombre completo", value=user.full_name)
                    .props("outlined dense autocomplete=name")
                    .classes("kz-field w-full")
                )
                email = (
                    ui.input("Correo electrónico", value=user.email)
                    .props("outlined dense type=email autocomplete=email")
                    .classes("kz-field w-full")
                )
                current_password = (
                    ui.input(
                        "Contraseña actual (solo si cambias el correo)",
                        password=True,
                        password_toggle_button=True,
                    )
                    .props("outlined dense autocomplete=current-password")
                    .classes("kz-field w-full")
                )
                profile_error = error_label()

                def save_profile() -> None:
                    clear_error(profile_error)
                    try:
                        payload = ProfileUpdate(
                            full_name=full_name.value or "",
                            email=email.value or "",
                            current_password=current_password.value or None,
                        )
                    except PydanticValidationError as exc:
                        show_error(profile_error, first_validation_message(exc))
                        return
                    try:
                        with get_database().session() as session:
                            AuthService(session).update_profile(user.id, payload)
                    except (ConflictError, AuthenticationError) as exc:
                        show_error(profile_error, exc.message)
                        return
                    except SQLAlchemyError:
                        logger.exception("Error de MySQL al actualizar el perfil")
                        show_error(
                            profile_error,
                            "No se pudo actualizar el perfil. Intenta nuevamente.",
                        )
                        return
                    ui.navigate.to("/profile?actualizado=1")

                ui.button("Guardar cambios", on_click=save_profile).props(
                    "unelevated no-caps"
                ).style("align-self: flex-start")

        with ui.element("div").classes("kz-card kz-card-pad"):
            ui.label("Resumen de la cuenta").classes("kz-card-title")
            ui.label("Información interna, sin datos sensibles.").classes("kz-card-caption").style(
                "margin-bottom: 10px"
            )
            info_row("Nombre", user.full_name)
            info_row("Correo", user.email)
            info_row("Miembro desde", format_date(user.created_at.date()))
            with ui.element("div").classes("kz-info-row"):
                ui.label("Estado").classes("kz-info-label")
                with ui.row().classes("items-center gap-1 no-wrap"):
                    ui.element("span").classes("kz-status-dot")
                    ui.label("Cuenta activa").classes("kz-info-value")
            ui.label(
                "Kaizen no almacena contraseñas en texto plano ni solicita datos bancarios."
            ).classes("kz-help").style("margin-top: 14px")

    with ui.element("div").classes("kz-card kz-card-pad w-full"):
        ui.label("Cambiar contraseña").classes("kz-card-title")
        ui.label(
            "Al cambiarla se cerrará tu sesión y deberás iniciar de nuevo con la nueva clave."
        ).classes("kz-card-caption").style("margin-bottom: 18px")
        with ui.element("div").classes("kz-form-grid"):
            current_password = (
                ui.input("Contraseña actual", password=True, password_toggle_button=True)
                .props("outlined dense autocomplete=current-password")
                .classes("kz-field w-full")
            )
            new_password = (
                ui.input("Nueva contraseña", password=True, password_toggle_button=True)
                .props("outlined dense autocomplete=new-password")
                .classes("kz-field w-full")
            )
            confirm_password = (
                ui.input("Confirmar nueva contraseña", password=True, password_toggle_button=True)
                .props("outlined dense autocomplete=new-password")
                .classes("kz-field w-full")
            )
        password_error = error_label()

        def change_password() -> None:
            clear_error(password_error)
            try:
                payload = PasswordChange(
                    current_password=current_password.value or "",
                    new_password=new_password.value or "",
                    confirm_password=confirm_password.value or "",
                )
            except PydanticValidationError as exc:
                show_error(password_error, first_validation_message(exc))
                return
            try:
                with get_database().session() as session:
                    AuthService(session).change_password(user.id, payload)
            except AuthenticationError as exc:
                show_error(password_error, exc.message)
                return
            except SQLAlchemyError:
                logger.exception("Error de MySQL al cambiar la contraseña")
                show_error(password_error, "No se pudo cambiar la contraseña. Intenta nuevamente.")
                return

            clear_session()
            ui.notify("Contraseña actualizada. Inicia sesión nuevamente.", type="positive")
            ui.navigate.to("/login?clave=actualizada")

        ui.button("Actualizar contraseña", on_click=change_password).props(
            "unelevated no-caps"
        ).style("margin-top: 16px; align-self: flex-start")

    with ui.dialog() as delete_dialog, ui.card().classes("kz-dialog-card"):
        ui.label("Eliminar cuenta definitivamente").classes("kz-dialog-title")
        ui.label(
            "Se borrarán tu perfil, categorías, movimientos, recordatorios y metas. "
            "Esta acción es irreversible y no se puede deshacer."
        ).classes("kz-dialog-caption").style("white-space: normal")
        delete_password = (
            ui.input("Confirma tu contraseña", password=True, password_toggle_button=True)
            .props("outlined dense autocomplete=current-password")
            .classes("kz-field w-full")
        )
        delete_error = error_label()
        with ui.row().classes("w-full justify-end gap-2").style("margin-top: 22px"):
            ui.button("Cancelar", on_click=delete_dialog.close).props(
                "flat no-caps color=grey-8"
            )

            def confirm_delete_account() -> None:
                clear_error(delete_error)
                try:
                    with get_database().session() as session:
                        AuthService(session).delete_account(
                            user.id, delete_password.value or ""
                        )
                except (AuthenticationError, DataValidationError) as exc:
                    show_error(delete_error, exc.message)
                    return
                except SQLAlchemyError:
                    logger.exception("Error de MySQL al eliminar la cuenta")
                    show_error(
                        delete_error,
                        "No se pudo eliminar la cuenta. Intenta nuevamente.",
                    )
                    return
                delete_dialog.close()
                clear_session()
                ui.notify("Tu cuenta y tus datos fueron eliminados.", type="positive")
                ui.navigate.to("/login?cuenta=eliminada")

            ui.button("Eliminar definitivamente", on_click=confirm_delete_account).props(
                "unelevated no-caps color=negative"
            )

    with ui.element("div").classes("kz-card kz-card-pad w-full"):
        ui.label("Zona de peligro").classes("kz-card-title")
        ui.label(
            "Eliminar la cuenta borra permanentemente todos tus datos financieros. "
            "Solo se permite tras confirmar tu contraseña actual."
        ).classes("kz-card-caption").style("margin-bottom: 14px")
        def open_delete_account() -> None:
            delete_password.set_value("")
            clear_error(delete_error)
            delete_dialog.open()

        ui.button(
            "Eliminar mi cuenta",
            icon="delete_forever",
            on_click=open_delete_account,
        ).props("outline no-caps color=negative")

    with ui.element("div").classes("kz-card kz-card-pad w-full"):
        ui.label("Alcance de esta entrega").classes("kz-card-title")
        ui.label(
            "Kaizen 0.2.0 incluye autenticación, dashboard, categorías, transacciones, "
            "recordatorios y exportación de reportes. Las metas de ahorro están identificadas "
            "como trabajo futuro en el documento académico y en docs/estado.md."
        ).classes("kz-page-subtitle").style("margin-top: 6px")


__all__ = ["profile_page"]
