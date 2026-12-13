"""Esquemas Pydantic de entrada.

La validación de formato ocurre aquí; las reglas que dependen de la base de
datos (unicidad, propiedad de un recurso) viven en los servicios.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

from app.database.models.enums import TransactionType
from app.utils.time import today_local

PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128
NAME_MAX_LENGTH = 120


def normalize_email(value: str) -> str:
    return value.strip().lower()


def normalize_name(value: str) -> str:
    normalized = " ".join(value.strip().split())
    if len(normalized) < 2:
        raise ValueError("debe tener al menos 2 caracteres.")
    if len(normalized) > NAME_MAX_LENGTH:
        raise ValueError(f"no puede superar {NAME_MAX_LENGTH} caracteres.")
    return normalized


def validate_password_strength(value: str) -> str:
    if len(value) < PASSWORD_MIN_LENGTH:
        raise ValueError(f"debe tener al menos {PASSWORD_MIN_LENGTH} caracteres.")
    if len(value) > PASSWORD_MAX_LENGTH:
        raise ValueError(f"no puede superar {PASSWORD_MAX_LENGTH} caracteres.")
    if not any(char.isalpha() for char in value):
        raise ValueError("debe incluir al menos una letra.")
    if not any(char.isdigit() for char in value):
        raise ValueError("debe incluir al menos un número.")
    return value


class StrictInputModel(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class UserCreate(StrictInputModel):
    full_name: str = Field(min_length=2, max_length=NAME_MAX_LENGTH)
    email: EmailStr
    password: str = Field(min_length=PASSWORD_MIN_LENGTH, max_length=PASSWORD_MAX_LENGTH)
    accept_privacy_policy: bool = Field(
        ...,
        description=(
            "Aceptación explícita de los términos y de la política de tratamiento "
            "de datos personales."
        ),
    )

    @field_validator("full_name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        return normalize_name(value)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: EmailStr) -> str:
        return normalize_email(str(value))

    @field_validator("password")
    @classmethod
    def strong_password(cls, value: str) -> str:
        return validate_password_strength(value)

    @field_validator("accept_privacy_policy")
    @classmethod
    def require_privacy_acceptance(cls, value: bool) -> bool:
        if not value:
            raise ValueError(
                "debes aceptar los términos y la política de tratamiento de datos "
                "personales para crear la cuenta."
            )
        return value


class UserLogin(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=1, max_length=PASSWORD_MAX_LENGTH)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: EmailStr) -> str:
        return normalize_email(str(value))


class ProfileUpdate(StrictInputModel):
    full_name: str = Field(min_length=2, max_length=NAME_MAX_LENGTH)
    email: EmailStr
    current_password: str | None = Field(
        default=None,
        max_length=PASSWORD_MAX_LENGTH,
        description="Obligatoria cuando se cambia el correo electrónico.",
    )

    @field_validator("full_name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        return normalize_name(value)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: EmailStr) -> str:
        return normalize_email(str(value))


class PasswordChange(StrictInputModel):
    current_password: str = Field(min_length=1, max_length=PASSWORD_MAX_LENGTH)
    new_password: str = Field(min_length=PASSWORD_MIN_LENGTH, max_length=PASSWORD_MAX_LENGTH)
    confirm_password: str = Field(min_length=PASSWORD_MIN_LENGTH, max_length=PASSWORD_MAX_LENGTH)

    @field_validator("new_password")
    @classmethod
    def strong_password(cls, value: str) -> str:
        return validate_password_strength(value)

    @model_validator(mode="after")
    def passwords_match(self) -> "PasswordChange":
        if self.new_password != self.confirm_password:
            raise ValueError("la nueva contraseña y su confirmación no coinciden.")
        if self.current_password == self.new_password:
            raise ValueError("la nueva contraseña debe ser diferente a la actual.")
        return self


class CategoryCreate(StrictInputModel):
    name: str = Field(min_length=2, max_length=80)
    kind: TransactionType
    description: str | None = Field(default=None, max_length=255)

    @field_validator("name")
    @classmethod
    def clean_category_name(cls, value: str) -> str:
        normalized = " ".join(value.strip().split())
        if len(normalized) < 2:
            raise ValueError("debe tener al menos 2 caracteres.")
        return normalized

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = " ".join(value.strip().split())
        return normalized or None


class CategoryUpdate(CategoryCreate):
    pass


PositiveMoney = Annotated[
    Decimal,
    Field(gt=0, max_digits=14, decimal_places=2, description="Monto positivo con dos decimales"),
]


class TransactionCreate(StrictInputModel):
    category_id: int = Field(gt=0)
    amount: PositiveMoney
    occurred_on: date
    description: str = Field(min_length=1, max_length=255)
    kind: TransactionType | None = Field(
        default=None,
        description="Tipo esperado; se valida contra la categoría seleccionada.",
    )

    @field_validator("occurred_on", mode="before")
    @classmethod
    def validate_date(cls, value: object) -> date:
        if isinstance(value, date) and not isinstance(value, str):
            parsed = value
        elif isinstance(value, str):
            try:
                parsed = date.fromisoformat(value.strip())
            except ValueError as exc:
                raise ValueError("debe tener el formato AAAA-MM-DD.") from exc
        else:
            raise ValueError("debe ser una fecha válida.")
        if parsed > today_local():
            raise ValueError("no puede ser una fecha futura.")
        if parsed.year < 2000:
            raise ValueError("no puede ser anterior al año 2000.")
        return parsed

    @field_validator("description")
    @classmethod
    def clean_transaction_description(cls, value: str) -> str:
        normalized = " ".join(value.strip().split())
        if not normalized:
            raise ValueError("es obligatoria.")
        return normalized

    @field_validator("amount")
    @classmethod
    def normalize_amount(cls, value: Decimal) -> Decimal:
        return value.quantize(Decimal("0.01"))


class TransactionUpdate(TransactionCreate):
    pass


class ReminderCreate(StrictInputModel):
    """Datos de un recordatorio de pago (RF10)."""

    title: str = Field(min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=14,
        decimal_places=2,
        description="Valor estimado opcional; si falta se solicita al pagar.",
    )
    start_date: date | None = None
    due_date: date
    category_id: int | None = Field(default=None, gt=0)

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        normalized = " ".join(value.strip().split())
        if len(normalized) < 2:
            raise ValueError("debe tener al menos 2 caracteres.")
        return normalized

    @field_validator("description")
    @classmethod
    def clean_reminder_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = " ".join(value.strip().split())
        return normalized or None

    @field_validator("start_date", "due_date", mode="before")
    @classmethod
    def parse_reminder_date(cls, value: object) -> date | None:
        if value is None or value == "":
            return None
        if isinstance(value, date) and not isinstance(value, str):
            return value
        if isinstance(value, str):
            try:
                return date.fromisoformat(value.strip())
            except ValueError as exc:
                raise ValueError("debe tener el formato AAAA-MM-DD.") from exc
        raise ValueError("debe ser una fecha válida.")

    @field_validator("amount")
    @classmethod
    def normalize_reminder_amount(cls, value: Decimal | None) -> Decimal | None:
        return None if value is None else value.quantize(Decimal("0.01"))

    @model_validator(mode="after")
    def validate_reminder_range(self) -> "ReminderCreate":
        if self.start_date and self.due_date < self.start_date:
            raise ValueError(
                "la fecha límite no puede ser anterior a la fecha de inicio."
            )
        return self


class ReminderUpdate(ReminderCreate):
    pass


class ReminderPayment(StrictInputModel):
    """Datos para convertir un recordatorio pendiente en un gasto real."""

    amount: Annotated[
        Decimal,
        Field(gt=0, max_digits=14, decimal_places=2),
    ]
    occurred_on: date = Field(default_factory=today_local)
    category_id: int | None = Field(default=None, gt=0)

    @field_validator("occurred_on", mode="before")
    @classmethod
    def parse_payment_date(cls, value: object) -> date:
        if isinstance(value, date) and not isinstance(value, str):
            parsed = value
        elif isinstance(value, str):
            try:
                parsed = date.fromisoformat(value.strip())
            except ValueError as exc:
                raise ValueError("debe tener el formato AAAA-MM-DD.") from exc
        else:
            raise ValueError("debe ser una fecha válida.")
        if parsed > today_local():
            raise ValueError("no puede ser una fecha futura.")
        if parsed.year < 2000:
            raise ValueError("no puede ser anterior al año 2000.")
        return parsed

    @field_validator("amount")
    @classmethod
    def normalize_payment_amount(cls, value: Decimal) -> Decimal:
        return value.quantize(Decimal("0.01"))


class CategoryFilter(StrictInputModel):
    kind: TransactionType | None = None
    search: str | None = Field(default=None, max_length=80)


class TransactionFilter(StrictInputModel):
    start_date: date | None = None
    end_date: date | None = None
    kind: TransactionType | None = None
    category_id: int | None = Field(default=None, gt=0)
    search: str | None = Field(default=None, max_length=100)
    limit: int = Field(default=100, ge=1, le=500)

    @field_validator("start_date", "end_date", mode="before")
    @classmethod
    def parse_optional_date(cls, value: object) -> date | None:
        if value is None or value == "":
            return None
        if isinstance(value, str):
            try:
                return date.fromisoformat(value.strip())
            except ValueError as exc:
                raise ValueError("debe tener el formato AAAA-MM-DD.") from exc
        return value

    @field_validator("search")
    @classmethod
    def clean_search(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = " ".join(value.strip().split())
        return normalized or None

    @model_validator(mode="after")
    def validate_range(self) -> "TransactionFilter":
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("la fecha inicial no puede ser posterior a la final.")
        return self


__all__ = [
    "CategoryCreate",
    "CategoryFilter",
    "CategoryUpdate",
    "PASSWORD_MAX_LENGTH",
    "PASSWORD_MIN_LENGTH",
    "PasswordChange",
    "ProfileUpdate",
    "ReminderCreate",
    "ReminderPayment",
    "ReminderUpdate",
    "TransactionCreate",
    "TransactionFilter",
    "TransactionUpdate",
    "UserCreate",
    "UserLogin",
    "normalize_email",
    "normalize_name",
    "validate_password_strength",
]
