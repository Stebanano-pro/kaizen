"""Configuración central de Kaizen.

Toda la configuración sensible se obtiene de variables de entorno con el
prefijo ``KAIZEN_``. El archivo ``.env`` es opcional y nunca debe versionarse.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal
from urllib.parse import urlparse

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url


class Settings(BaseSettings):
    """Configuración validada de la aplicación."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="KAIZEN_",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Kaizen"
    environment: Literal["development", "testing", "production"] = "development"
    debug: bool = False
    log_level: str = "INFO"
    show_browser: bool = True

    secret_key: SecretStr = Field(
        ...,
        min_length=32,
        description="Clave usada por NiceGUI para firmar el almacenamiento de sesión.",
    )

    database_url: SecretStr = Field(
        default=SecretStr(
            "mysql+pymysql://kaizen_app:CLAVE_DE_EJEMPLO@127.0.0.1:3306/kaizen"
            "?charset=utf8mb4"
        ),
        description="URL de conexión SQLAlchemy. En producción debe ser MySQL.",
    )
    db_echo: bool = False

    host: str = "127.0.0.1"
    port: int = Field(default=8080, ge=1, le=65535)
    session_https_only: bool = False

    currency: str = "COP"
    timezone: str = "America/Bogota"

    @field_validator("secret_key")
    @classmethod
    def validate_secret_key(cls, value: SecretStr) -> SecretStr:
        raw = value.get_secret_value()
        if len(raw) < 32:
            raise ValueError("KAIZEN_SECRET_KEY debe tener al menos 32 caracteres.")
        if raw.lower().startswith("cambia-esto"):
            raise ValueError(
                "KAIZEN_SECRET_KEY todavía contiene el valor de ejemplo. "
                "Genera una clave aleatoria antes de iniciar Kaizen."
            )
        return value

    @model_validator(mode="after")
    def validate_database_url(self) -> "Settings":
        raw = self.database_url.get_secret_value()
        if not raw.startswith(("mysql+pymysql://", "mysql://")):
            # SQLite solo se admite para pruebas automatizadas y smoke tests.
            # La aplicación de desarrollo y producción debe usar MySQL.
            if self.environment != "testing" or not raw.startswith("sqlite"):
                raise ValueError(
                    "KAIZEN_DATABASE_URL debe apuntar a MySQL mediante "
                    "mysql+pymysql://. SQLite solo se permite con "
                    "KAIZEN_ENVIRONMENT=testing para pruebas automatizadas."
                )
        try:
            make_url(raw)
        except Exception as exc:  # pragma: no cover - mensaje de configuración
            raise ValueError("KAIZEN_DATABASE_URL no tiene un formato válido.") from exc
        return self

    @model_validator(mode="after")
    def validate_production(self) -> "Settings":
        if self.environment == "production" and not self.session_https_only:
            raise ValueError(
                "En producción KAIZEN_SESSION_HTTPS_ONLY debe ser true. "
                "Kaizen no debe exponer la cookie de sesión por HTTP."
            )
        return self

    @property
    def is_development(self) -> bool:
        return self.environment == "development"

    @property
    def database_dsn(self) -> str:
        """Devuelve la URL real solo en el momento de abrir la conexión."""
        return self.database_url.get_secret_value()

    def safe_database_url(self) -> str:
        """URL sin contraseña, apta para logs y mensajes de diagnóstico."""
        try:
            return make_url(self.database_dsn).render_as_string(hide_password=True)
        except Exception:  # pragma: no cover - defensivo
            return "<configuración de base de datos no válida>"

    def database_name(self) -> str:
        return urlparse(self.database_dsn).path.lstrip("/") or "<sin nombre>"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Configuración única por proceso (se puede limpiar en pruebas)."""
    return Settings()
