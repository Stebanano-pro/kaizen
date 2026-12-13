"""Limitación de intentos fallidos de inicio de sesión (RF02).

El estado vive en memoria del proceso. No sustituye un sistema distribuido de
rate limiting, pero bloquea temporalmente la fuerza bruta contra una cuenta
sin añadir tablas ni afectar la persistencia financiera.
"""

from __future__ import annotations

import time
from collections.abc import Callable


class LoginThrottle:
    def __init__(
        self,
        *,
        max_attempts: int = 5,
        window_seconds: int = 15 * 60,
        lock_seconds: int = 15 * 60,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self.lock_seconds = lock_seconds
        self._clock = clock
        self._failures: dict[str, list[float]] = {}
        self._locked_until: dict[str, float] = {}

    @staticmethod
    def _key(identifier: str) -> str:
        return identifier.strip().lower()

    def _prune(self, key: str, now: float) -> None:
        cutoff = now - self.window_seconds
        recent = [stamp for stamp in self._failures.get(key, []) if stamp >= cutoff]
        if recent:
            self._failures[key] = recent
        else:
            self._failures.pop(key, None)

    def is_locked(self, identifier: str) -> bool:
        key = self._key(identifier)
        now = self._clock()
        until = self._locked_until.get(key)
        if until is None:
            return False
        if until <= now:
            self._locked_until.pop(key, None)
            self._failures.pop(key, None)
            return False
        return True

    def retry_after_seconds(self, identifier: str) -> int:
        key = self._key(identifier)
        until = self._locked_until.get(key)
        if until is None:
            return 0
        return max(0, int(round(until - self._clock())))

    def register_failure(self, identifier: str) -> None:
        key = self._key(identifier)
        now = self._clock()
        self._prune(key, now)
        failures = self._failures.setdefault(key, [])
        failures.append(now)
        if len(failures) >= self.max_attempts:
            self._locked_until[key] = now + self.lock_seconds
            self._failures.pop(key, None)

    def reset(self, identifier: str) -> None:
        key = self._key(identifier)
        self._failures.pop(key, None)
        self._locked_until.pop(key, None)


login_throttle = LoginThrottle()


__all__ = ["LoginThrottle", "login_throttle"]
