"""Traducción de errores de validación de Pydantic a mensajes de interfaz."""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError as PydanticValidationError

FIELD_LABELS = {
    "full_name": "Nombre",
    "email": "Correo electrónico",
    "password": "Contraseña",
    "confirm_password": "Confirmación de contraseña",
    "current_password": "Contraseña actual",
    "new_password": "Nueva contraseña",
    "name": "Nombre",
    "kind": "Tipo",
    "description": "Descripción",
    "category_id": "Categoría",
    "amount": "Monto",
    "occurred_on": "Fecha",
    "target_amount": "Monto objetivo",
    "deadline": "Fecha límite",
    "due_date": "Fecha límite",
    "start_date": "Fecha de inicio",
    "title": "Título",
    "transaction_id": "Movimiento",
}


def first_validation_message(exc: PydanticValidationError) -> str:
    """Devuelve el primer error en español, sin detalles internos."""
    if not exc.errors():
        return "Revisa los datos ingresados."

    error: dict[str, Any] = exc.errors()[0]
    location = error.get("loc", ())
    field = str(location[-1]) if location else ""
    label = FIELD_LABELS.get(field, "Dato")
    message = str(error.get("msg", "valor no válido"))

    translations = {
        "value is not a valid email address": "ingresa un correo electrónico válido.",
        "String should have at least": "el valor es demasiado corto.",
        "String should have at most": "el valor es demasiado largo.",
        "Input should be a valid integer": "debe ser un número entero.",
        "Input should be a valid number": "debe ser un número.",
        "Input should be a valid date": "debe ser una fecha válida.",
        "Input should be greater than 0": "debe ser mayor que cero.",
        "Field required": "es obligatorio.",
    }
    lower = message.lower()
    for fragment, translated in translations.items():
        if fragment.lower() in lower:
            message = translated
            break

    if "value is not a valid email address" in lower:
        message = "ingresa un correo electrónico válido."
    elif "field required" in lower:
        message = "es obligatorio."
    elif message.startswith("Value error, "):
        message = message.removeprefix("Value error, ")

    return f"{label}: {message}"


__all__ = ["first_validation_message"]
