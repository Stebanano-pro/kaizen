"""Limitación de intentos de login (RF02, excepción de fuerza bruta)."""

from __future__ import annotations

from app.core.login_throttle import LoginThrottle


def test_account_locks_after_max_failures_and_expires() -> None:
    now = [1000.0]
    throttle = LoginThrottle(max_attempts=3, lock_seconds=60, clock=lambda: now[0])

    assert throttle.is_locked("ANA@example.com") is False
    for _ in range(2):
        throttle.register_failure("ana@example.com")
    assert throttle.is_locked("ANA@example.com") is False

    throttle.register_failure("ana@example.com")
    assert throttle.is_locked("ana@example.com") is True
    assert throttle.retry_after_seconds("ana@example.com") == 60

    now[0] += 61
    assert throttle.is_locked("ana@example.com") is False


def test_successful_login_resets_failures() -> None:
    throttle = LoginThrottle(max_attempts=2, clock=lambda: 0.0)
    throttle.register_failure("ana@example.com")
    throttle.reset("ana@example.com")
    throttle.register_failure("ana@example.com")
    assert throttle.is_locked("ana@example.com") is False


def test_old_failures_outside_window_do_not_accumulate() -> None:
    now = [0.0]
    throttle = LoginThrottle(
        max_attempts=2,
        window_seconds=30,
        clock=lambda: now[0],
    )
    throttle.register_failure("ana@example.com")
    now[0] += 31
    throttle.register_failure("ana@example.com")
    assert throttle.is_locked("ana@example.com") is False
