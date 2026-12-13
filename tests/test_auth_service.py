from __future__ import annotations

import pytest

from app.core.auth import require_authenticated, resolve_authenticated_user
from app.core.exceptions import AuthenticationError, ConflictError, DataValidationError
from app.core.security import verify_password
from app.database.models import User
from app.legal import PRIVACY_POLICY_VERSION
from app.schemas.user import PasswordChange, ProfileUpdate, UserCreate
from app.services.auth_service import AuthService


def test_register_creates_user_and_default_categories(database, register_user) -> None:
    user = register_user(full_name="Ana Pérez", email="ANA@example.com")
    assert user.email == "ana@example.com"
    assert user.is_active is True

    with database.session() as session:
        entity = session.get(User, user.id)
        assert entity is not None
        assert entity.password_hash != "Clave1234"
        assert verify_password("Clave1234", entity.password_hash)
        assert entity.privacy_accepted_at is not None
        assert entity.privacy_policy_version == PRIVACY_POLICY_VERSION
        categories = AuthService(session).categories.list_with_counts(user.id)
        assert len(categories) == 10
        assert {category.kind.value for category, _ in categories} == {"income", "expense"}


def test_register_rejects_missing_privacy_consent(database) -> None:
    # Simula una llamada que evadió la validación de Pydantic. El servicio
    # también debe negarse a crear la cuenta sin consentimiento.
    payload = UserCreate.model_construct(
        full_name="Ana Pérez",
        email="ana@example.com",
        password="Clave1234",
        accept_privacy_policy=False,
    )
    with database.session() as session:
        with pytest.raises(DataValidationError):
            AuthService(session).register(payload)

    with database.session() as session:
        assert AuthService(session).users.get_by_email("ana@example.com") is None


def test_duplicate_email_is_rejected_case_insensitively(database, register_user) -> None:
    register_user(email="ana@example.com")
    with database.session() as session:
        with pytest.raises(ConflictError):
            AuthService(session).register(
                UserCreate(
                    full_name="Otra Ana",
                    email="ANA@EXAMPLE.COM",
                    password="Clave1234",
                    accept_privacy_policy=True,
                )
            )


def test_login_correct_and_incorrect(database, register_user) -> None:
    user = register_user(email="ana@example.com", password="Clave1234")
    with database.session() as session:
        authenticated = AuthService(session).authenticate("ANA@example.com", "Clave1234")
        assert authenticated.id == user.id

    with database.session() as session:
        with pytest.raises(AuthenticationError):
            AuthService(session).authenticate("ana@example.com", "Incorrecta123")

    with database.session() as session:
        with pytest.raises(AuthenticationError):
            AuthService(session).authenticate("nadie@example.com", "Clave1234")


def test_inactive_user_cannot_login(database, register_user) -> None:
    user = register_user()
    with database.session() as session:
        entity = session.get(User, user.id)
        assert entity is not None
        entity.is_active = False
        session.flush()

    with database.session() as session:
        with pytest.raises(AuthenticationError):
            AuthService(session).authenticate(user.email, "Clave1234")
        assert AuthService(session).get_active_user(user.id) is None


def test_profile_update_and_email_conflict(database, register_user) -> None:
    first = register_user(email="ana@example.com")
    second = register_user(full_name="Beto Ruiz", email="beto@example.com")

    with database.session() as session:
        # Cambiar el nombre no exige contraseña.
        renamed = AuthService(session).update_profile(
            first.id,
            ProfileUpdate(full_name="Ana María Pérez", email="ana@example.com"),
        )
        assert renamed.full_name == "Ana María Pérez"

        # Cambiar el correo exige la contraseña actual (RF-09).
        with pytest.raises(AuthenticationError):
            AuthService(session).update_profile(
                first.id,
                ProfileUpdate(full_name="Ana María Pérez", email="nueva@example.com"),
            )
        with pytest.raises(AuthenticationError):
            AuthService(session).update_profile(
                first.id,
                ProfileUpdate(
                    full_name="Ana María Pérez",
                    email="nueva@example.com",
                    current_password="Incorrecta1",
                ),
            )

        updated = AuthService(session).update_profile(
            first.id,
            ProfileUpdate(
                full_name="Ana María Pérez",
                email="nueva@example.com",
                current_password="Clave1234",
            ),
        )
        assert updated.email == "nueva@example.com"

    with database.session() as session:
        with pytest.raises(ConflictError):
            AuthService(session).update_profile(
                second.id,
                ProfileUpdate(
                    full_name="Beto Ruiz",
                    email="nueva@example.com",
                    current_password="Clave1234",
                ),
            )


def test_change_password(database, register_user) -> None:
    user = register_user(password="Clave1234")
    with database.session() as session:
        with pytest.raises(AuthenticationError):
            AuthService(session).change_password(
                user.id,
                PasswordChange(
                    current_password="Incorrecta1",
                    new_password="Nueva1234",
                    confirm_password="Nueva1234",
                ),
            )

    with database.session() as session:
        AuthService(session).change_password(
            user.id,
            PasswordChange(
                current_password="Clave1234",
                new_password="Nueva1234",
                confirm_password="Nueva1234",
            ),
        )

    with database.session() as session:
        assert AuthService(session).authenticate(user.email, "Nueva1234").id == user.id
        with pytest.raises(AuthenticationError):
            AuthService(session).authenticate(user.email, "Clave1234")


def test_session_resolution_and_guard(database, register_user, monkeypatch) -> None:
    user = register_user()
    with database.session() as session:
        assert resolve_authenticated_user(session, None) is None
        assert resolve_authenticated_user(session, 999999) is None
        assert resolve_authenticated_user(session, user.id).id == user.id

    import app.core.auth as auth_module

    monkeypatch.setattr(auth_module, "get_session_user_id", lambda: None)
    with database.session() as session:
        assert require_authenticated(session) is None

    monkeypatch.setattr(auth_module, "get_session_user_id", lambda: user.id)
    with database.session() as session:
        assert require_authenticated(session).id == user.id

    with database.session() as session:
        entity = session.get(User, user.id)
        assert entity is not None
        entity.is_active = False
        session.flush()

    with database.session() as session:
        assert resolve_authenticated_user(session, user.id) is None
