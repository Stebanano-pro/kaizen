"""Registro de todas las páginas de Kaizen.

Importar este paquete durante el arranque garantiza que NiceGUI conozca las
rutas. No se ejecutan consultas a MySQL en el momento de importar.
"""

from app.ui.pages import (  # noqa: F401
    categories,
    dashboard,
    login,
    logout,
    privacy,
    profile,
    register,
    reminders,
    reports,
    savings_goals,
    transactions,
)

__all__ = [
    "categories",
    "dashboard",
    "login",
    "logout",
    "privacy",
    "profile",
    "register",
    "reminders",
    "reports",
    "savings_goals",
    "transactions",
]
