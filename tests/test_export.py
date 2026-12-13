"""Exportación de reportes Excel/PDF (RF08) con datos reales y aislados."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from io import BytesIO

from openpyxl import load_workbook

from app.database.models.enums import TransactionType
from app.schemas.user import TransactionCreate, TransactionFilter
from app.services.category_service import CategoryService
from app.services.export_service import (
    ReportContext,
    build_excel_report,
    build_pdf_report,
    report_filename,
)
from app.services.transaction_service import TransactionService


def _find(categories, name: str):
    return next(category for category in categories if category.name == name)


def _report_for(database, user):
    with database.session() as session:
        categories = CategoryService(session).list(user.id)
        service = TransactionService(session)
        service.create(
            user.id,
            TransactionCreate(
                category_id=_find(categories, "Salario").id,
                amount=Decimal("1200000.00"),
                occurred_on=date.today(),
                description="Salario de prueba",
            ),
        )
        service.create(
            user.id,
            TransactionCreate(
                category_id=_find(categories, "Alimentación").id,
                amount=Decimal("45500.75"),
                occurred_on=date.today(),
                description="Mercado & <hogar>",
            ),
        )
        transactions = service.list_for_export(user.id, TransactionFilter())
        totals = service.totals(user.id, TransactionFilter())
        return ReportContext(
            user_name=user.full_name,
            user_email=user.email,
            period_label="Periodo de prueba",
            filters_label="Sin filtros adicionales",
            transactions=tuple(transactions),
            totals=totals,
        )


def test_export_list_ignores_view_limit(database, register_user) -> None:
    user = register_user()
    today = date.today()
    with database.session() as session:
        category = _find(CategoryService(session).list(user.id), "Ocio")
        service = TransactionService(session)
        for index in range(3):
            service.create(
                user.id,
                TransactionCreate(
                    category_id=category.id,
                    amount=Decimal("1000"),
                    occurred_on=today,
                    description=f"Registro {index}",
                ),
            )
        assert len(service.list(user.id, TransactionFilter(limit=1))) == 1
        assert len(service.list_for_export(user.id, TransactionFilter(limit=1))) == 3


def test_excel_report_has_headers_detail_totals_and_real_data(database, register_user) -> None:
    user = register_user()
    context = _report_for(database, user)
    assert context.count == 2
    assert context.totals.income == Decimal("1200000.00")
    assert context.totals.expense == Decimal("45500.75")
    assert context.totals.balance == Decimal("1154499.25")

    content = build_excel_report(context)
    assert content.startswith(b"PK")
    workbook = load_workbook(BytesIO(content))
    assert workbook.sheetnames == ["Movimientos", "Resumen por categoría"]

    sheet = workbook["Movimientos"]
    assert sheet["A1"].value == "Kaizen - Reporte financiero"
    assert sheet["A7"].value == "Fecha"
    assert sheet["B7"].value == "Tipo"
    descriptions = {
        sheet.cell(row=row, column=4).value for row in range(8, 10)
    }
    assert "Mercado & <hogar>" in descriptions
    assert "Salario de prueba" in descriptions
    amounts = [sheet.cell(row=row, column=5).value for row in range(8, 10)]
    assert sorted(float(value) for value in amounts) == [45500.75, 1200000.0]

    summary_values = {
        sheet.cell(row=row, column=4).value: sheet.cell(row=row, column=5).value
        for row in range(12, 16)
    }
    assert float(summary_values["Ingresos"]) == 1200000.0
    assert float(summary_values["Gastos"]) == 45500.75
    assert float(summary_values["Balance"]) == 1154499.25
    assert int(summary_values["Movimientos"]) == 2

    categories = workbook["Resumen por categoría"]
    category_names = {
        categories.cell(row=row, column=2).value for row in range(4, 6)
    }
    assert category_names == {"Salario", "Alimentación"}


def test_pdf_report_is_a_real_pdf_document(database, register_user) -> None:
    user = register_user()
    context = _report_for(database, user)
    content = build_pdf_report(context)
    assert content.startswith(b"%PDF")
    assert len(content) > 2000
    assert b"%%EOF" in content[-1024:]


def test_report_filename_has_expected_extension() -> None:
    assert report_filename(".xlsx").startswith("kaizen_reporte_")
    assert report_filename("pdf").endswith(".pdf")
    assert report_filename("xlsx").endswith(".xlsx")


def test_export_list_applies_the_same_filters_as_the_history(
    database, register_user
) -> None:
    user = register_user()
    today = date.today()
    with database.session() as session:
        categories = CategoryService(session).list(user.id)
        service = TransactionService(session)
        service.create(
            user.id,
            TransactionCreate(
                category_id=_find(categories, "Salario").id,
                amount=Decimal("500000"),
                occurred_on=today,
                description="Ingreso quincenal",
            ),
        )
        service.create(
            user.id,
            TransactionCreate(
                category_id=_find(categories, "Alimentación").id,
                amount=Decimal("32000"),
                occurred_on=today,
                description="Mercado filtrado",
            ),
        )
        filtered = service.list_for_export(
            user.id,
            TransactionFilter(
                kind=TransactionType.EXPENSE,
                search="Mercado",
                start_date=today,
                end_date=today,
            ),
        )
        totals = service.totals(
            user.id,
            TransactionFilter(
                kind=TransactionType.EXPENSE,
                search="Mercado",
                start_date=today,
                end_date=today,
            ),
        )

    assert [item.description for item in filtered] == ["Mercado filtrado"]
    assert totals.count == 1
    assert totals.expense == Decimal("32000.00")
    assert totals.income == Decimal("0.00")


def test_reports_do_not_mix_users(database, register_user) -> None:
    ana = register_user(email="ana@example.com")
    beto = register_user(full_name="Beto Ruiz", email="beto@example.com")
    ana_context = _report_for(database, ana)

    with database.session() as session:
        transactions = TransactionService(session).list_for_export(beto.id)
        totals = TransactionService(session).totals(beto.id)
    assert transactions == []
    assert totals.count == 0
    assert {item.description for item in ana_context.transactions} == {
        "Salario de prueba",
        "Mercado & <hogar>",
    }

    with database.session() as session:
        categories = CategoryService(session).list(beto.id)
        TransactionService(session).create(
            beto.id,
            TransactionCreate(
                category_id=_find(categories, "Transporte").id,
                amount=Decimal("3200"),
                occurred_on=date.today(),
                description="Bus de Beto",
            ),
        )
        beto_transactions = TransactionService(session).list_for_export(beto.id)
    assert [item.description for item in beto_transactions] == ["Bus de Beto"]
    assert ana_context.count == 2
    assert TransactionType.EXPENSE in {item.kind for item in ana_context.transactions}
