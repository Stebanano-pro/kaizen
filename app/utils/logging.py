"""Configuración de logging con redacción de datos sensibles.

Regla: nunca registrar contraseñas, hashes, tokens, claves ni la URL completa
de la base de datos.
"""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "kaizen.log"

_CONFIGURED = False


class SensitiveDataFilter(logging.Filter):
    """Filtro defensivo para descartar mensajes que contengan credenciales."""

    _forbidden_fragments = (
        "password=",
        "password_hash",
        "contraseña=",
        "secret_key",
        "kaizen_secret_key",
    )

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage().lower()
        if any(fragment in message for fragment in self._forbidden_fragments):
            record.msg = "Mensaje de log omitido por contener datos sensibles."
            record.args = ()
        return True


def configure_logging(level: str = "INFO") -> None:
    """Configura consola y archivo rotativo una sola vez por proceso."""
    global _CONFIGURED
    if _CONFIGURED:
        return

    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
    except OSError:  # pragma: no cover - entorno de solo lectura
        pass

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    sensitive_filter = SensitiveDataFilter()

    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(formatter)
    console.addFilter(sensitive_filter)

    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    root.addHandler(console)

    try:
        file_handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=2_000_000,
            backupCount=3,
            encoding="utf-8",
        )
        file_handler.setFormatter(formatter)
        file_handler.addFilter(sensitive_filter)
        root.addHandler(file_handler)
    except OSError:  # pragma: no cover
        root.warning("No fue posible abrir el archivo de logs; se usará solo consola.")

    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


__all__ = ["configure_logging", "get_logger"]
