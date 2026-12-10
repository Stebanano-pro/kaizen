"""Modelos ORM de Kaizen.

Importar este paquete garantiza que SQLAlchemy registre todas las entidades y
pueda resolver las relaciones antes de crear metadatos o migraciones.
"""

from app.database.models.category import Category
from app.database.models.enums import GoalStatus, ReminderStatus, TransactionType
from app.database.models.reminder import Reminder
from app.database.models.savings_goal import SavingsGoal
from app.database.models.transaction import Transaction
from app.database.models.user import User

__all__ = [
    "Category",
    "GoalStatus",
    "Reminder",
    "ReminderStatus",
    "SavingsGoal",
    "Transaction",
    "TransactionType",
    "User",
]
