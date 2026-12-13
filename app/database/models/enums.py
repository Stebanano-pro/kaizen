"""Enumeraciones persistidas como cadenas controladas."""

from __future__ import annotations

from enum import StrEnum


class TransactionType(StrEnum):
    INCOME = "income"
    EXPENSE = "expense"

    @property
    def label(self) -> str:
        return "Ingreso" if self is TransactionType.INCOME else "Gasto"


class GoalStatus(StrEnum):
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ReminderStatus(StrEnum):
    PENDING = "pending"
    COMPLETED = "completed"
    DISMISSED = "dismissed"

    @property
    def label(self) -> str:
        return {
            ReminderStatus.PENDING: "Pendiente",
            ReminderStatus.COMPLETED: "Pagado",
            ReminderStatus.DISMISSED: "Omitido",
        }[self]


__all__ = ["GoalStatus", "ReminderStatus", "TransactionType"]
