"""Evidencia del consentimiento de tratamiento de datos personales.

Revision ID: 0003_privacy_consent
Revises: 0002_reminder_links
Create Date: 2026-12-13

Cambios aditivos y compatibles con usuarios existentes:

* ``users.privacy_accepted_at``: fecha y hora UTC en que el usuario aceptó la
  política de tratamiento de datos.
* ``users.privacy_policy_version``: versión de la política aceptada.

Los usuarios creados antes de esta migración quedan con ambos campos en
``NULL``; no se presume su consentimiento. Las nuevas cuentas los almacenan de
forma obligatoria.
"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003_privacy_consent"
down_revision: Union[str, None] = "0002_reminder_links"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "privacy_accepted_at",
            sa.DateTime(),
            nullable=True,
            comment="Fecha UTC en que el usuario aceptó la política de datos.",
        ),
    )
    op.add_column(
        "users",
        sa.Column(
            "privacy_policy_version",
            sa.String(length=20),
            nullable=True,
            comment="Versión de la política aceptada por el usuario.",
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "privacy_policy_version")
    op.drop_column("users", "privacy_accepted_at")
