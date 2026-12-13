"""Vínculos de recordatorios con categorías y movimientos.

Revision ID: 0002_reminder_links
Revises: 0001_initial
Create Date: 2026-12-11

Cambios aditivos, sin pérdida de datos:

* ``reminders.category_id``: categoría opcional con la que se clasifica el
  gasto cuando el recordatorio se marca como pagado (RF10).
* ``reminders.transaction_id``: vínculo único y opcional al movimiento de gasto
  generado (RF10).
* ``reminders.start_date``: inicio opcional del rango de pago (RF10).
* ``users.updated_at``: auditoría de la última actualización del perfil
  (coincide con el modelo E-R del documento académico).
"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_reminder_links"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )

    with op.batch_alter_table("reminders") as batch_op:
        batch_op.add_column(sa.Column("category_id", sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column("transaction_id", sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column("start_date", sa.Date(), nullable=True))
        batch_op.create_foreign_key(
            "fk_reminders_category_id_categories",
            "categories",
            ["category_id"],
            ["id"],
            ondelete="SET NULL",
        )
        batch_op.create_foreign_key(
            "fk_reminders_transaction_id_transactions",
            "transactions",
            ["transaction_id"],
            ["id"],
            ondelete="SET NULL",
        )
        batch_op.create_unique_constraint(
            "uq_reminders_transaction_id",
            ["transaction_id"],
        )


def downgrade() -> None:
    with op.batch_alter_table("reminders") as batch_op:
        batch_op.drop_constraint("uq_reminders_transaction_id", type_="unique")
        batch_op.drop_constraint(
            "fk_reminders_transaction_id_transactions",
            type_="foreignkey",
        )
        batch_op.drop_constraint(
            "fk_reminders_category_id_categories",
            type_="foreignkey",
        )
        batch_op.drop_column("start_date")
        batch_op.drop_column("transaction_id")
        batch_op.drop_column("category_id")

    op.drop_column("users", "updated_at")
