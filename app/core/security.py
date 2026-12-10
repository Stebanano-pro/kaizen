"""Utilidades de seguridad para contraseñas.

Se usa Argon2id mediante ``argon2-cffi``. Las contraseñas nunca se almacenan,
registran ni se pueden recuperar en texto plano.
"""

from __future__ import annotations

from functools import lru_cache

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

# Parámetros explícitos y alineados con las recomendaciones actuales de Argon2id.
_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=64 * 1024,  # 64 MiB
    parallelism=4,
    hash_len=32,
    salt_len=16,
)


def hash_password(password: str) -> str:
    """Genera un hash Argon2id con sal aleatoria."""
    if not password:
        raise ValueError("La contraseña no puede estar vacía.")
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verifica una contraseña sin lanzar excepciones al llamador."""
    if not password or not password_hash:
        return False
    try:
        return _hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def needs_rehash(password_hash: str) -> bool:
    """Indica si el hash debe actualizarse con los parámetros actuales."""
    if not password_hash:
        return True
    try:
        return _hasher.check_needs_rehash(password_hash)
    except InvalidHashError:
        return True


@lru_cache(maxsize=1)
def dummy_password_hash() -> str:
    """Hash de relleno para reducir diferencias de tiempo en login fallido.

    No representa a ningún usuario real y se genera una sola vez por proceso.
    """
    return hash_password("kaizen-timing-dummy-password-not-a-real-credential")
