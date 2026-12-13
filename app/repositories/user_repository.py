"""Acceso a datos de usuarios."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.models.user import User


class UserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(
        self,
        *,
        full_name: str,
        email: str,
        password_hash: str,
        privacy_accepted_at: datetime,
        privacy_policy_version: str,
    ) -> User:
        user = User(
            full_name=full_name,
            email=email,
            password_hash=password_hash,
            is_active=True,
            privacy_accepted_at=privacy_accepted_at,
            privacy_policy_version=privacy_policy_version,
        )
        self.session.add(user)
        self.session.flush()
        return user

    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        normalized = email.strip().lower()
        stmt = select(User).where(func.lower(User.email) == normalized).limit(1)
        return self.session.execute(stmt).scalar_one_or_none()

    def email_in_use(self, email: str, *, exclude_user_id: int | None = None) -> bool:
        normalized = email.strip().lower()
        stmt = select(User.id).where(func.lower(User.email) == normalized)
        if exclude_user_id is not None:
            stmt = stmt.where(User.id != exclude_user_id)
        return self.session.execute(stmt.limit(1)).first() is not None

    def update_password_hash(self, user: User, password_hash: str) -> None:
        user.password_hash = password_hash
        self.session.flush()


__all__ = ["UserRepository"]
