"""Las rutas de la interfaz deben registrarse al importar la aplicación."""

from __future__ import annotations


def test_all_pages_are_registered() -> None:
    from nicegui import app as nicegui_app

    import app.main  # noqa: F401  (importa y registra las páginas)

    registered = {
        getattr(route, "path", "")
        for route in nicegui_app.routes
    }
    expected = {
        "/",
        "/login",
        "/register",
        "/logout",
        "/tratamiento-de-datos",
        "/dashboard",
        "/categories",
        "/transactions",
        "/profile",
        "/savings-goals",
        "/reminders",
        "/reports",
    }
    assert expected <= registered


def test_private_pages_use_the_authenticated_decorator() -> None:
    import inspect

    from app.ui.pages import (
        categories,
        dashboard,
        profile,
        reminders,
        reports,
        savings_goals,
        transactions,
    )

    expected = {
        categories: "/categories",
        dashboard: "/dashboard",
        profile: "/profile",
        reminders: "/reminders",
        reports: "/reports",
        savings_goals: "/savings-goals",
        transactions: "/transactions",
    }
    for module, path in expected.items():
        source = inspect.getsource(module)
        assert f'authenticated_page(path="{path}"' in source, (
            f"{module.__name__} no declara su ruta con authenticated_page"
        )
