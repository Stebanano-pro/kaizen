"""Categorías iniciales creadas al registrar una cuenta.

Son datos de configuración, no movimientos financieros: no incluyen montos ni
historial ficticio. El usuario puede editarlas o eliminarlas.
"""

from __future__ import annotations

from app.database.models.enums import TransactionType

DEFAULT_CATEGORIES: tuple[tuple[str, TransactionType, str], ...] = (
    ("Salario", TransactionType.INCOME, "Ingresos por trabajo o contrato."),
    ("Otros ingresos", TransactionType.INCOME, "Ventas, reembolsos u otros ingresos."),
    ("Alimentación", TransactionType.EXPENSE, "Mercado, restaurantes y cafeterías."),
    ("Vivienda", TransactionType.EXPENSE, "Arriendo, administración y hogar."),
    ("Transporte", TransactionType.EXPENSE, "Transporte público, combustible y viajes."),
    ("Servicios", TransactionType.EXPENSE, "Agua, energía, internet y telefonía."),
    ("Salud", TransactionType.EXPENSE, "Medicamentos, consultas y bienestar."),
    ("Educación", TransactionType.EXPENSE, "Cursos, libros y materiales."),
    ("Ocio", TransactionType.EXPENSE, "Entretenimiento y actividades personales."),
    ("Otros gastos", TransactionType.EXPENSE, "Gastos que no encajan en otra categoría."),
)

__all__ = ["DEFAULT_CATEGORIES"]
