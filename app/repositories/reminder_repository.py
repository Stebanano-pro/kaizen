"""Acceso a datos de recordatorios, siempre acotado al usuario."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models.enums import ReminderStatus
from app.database.models.reminder import Reminder


class ReminderRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(
        self,
        *,
        user_id: int,
        title: str,
        description: str | None,
        amount: Decimal | None,
        start_date: date | None,
        due_date: date,
        category_id: int | None,
    ) -> Reminder:
        reminder = Reminder(
            user_id=user_id,
            title=title,
            description=description,
            amount=amount,
            start_date=start_date,
            due_date=due_date,
            category_id=category_id,
            status=ReminderStatus.PENDING,
        )
        self.session.add(reminder)
        self.session.flush()
        return reminder

    def get_for_user(self, reminder_id: int, user_id: int) -> Reminder | None:
        stmt = select(Reminder).where(
            Reminder.id == reminder_id,
            Reminder.user_id == user_id,
        )
        return self.session.execute(stmt).unique().scalar_one_or_none()

    def list_for_user(self, user_id: int) -> list[Reminder]:
        stmt = (
            select(Reminder)
            .where(Reminder.user_id == user_id)
            .order_by(Reminder.due_date.asc(), Reminder.id.desc())
        )
        return list(self.session.execute(stmt).unique().scalars().all())

    def pending_count(self, user_id: int) -> int:
        stmt = select(Reminder.id).where(
            Reminder.user_id == user_id,
            Reminder.status == ReminderStatus.PENDING,
        )
        return len(list(self.session.execute(stmt).scalars().all()))

    def delete(self, reminder: Reminder) -> None:
        self.session.delete(reminder)
        self.session.flush()


__all__ = ["ReminderRepository"]
