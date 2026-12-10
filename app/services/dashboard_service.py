"""Consultas agregadas para el dashboard."""

from __future__ import annotations

from datetime import date

from sqlalchemy.orm import Session

from app.repositories.transaction_repository import TransactionRepository
from app.services.dto import CategoryTotal, FinanceSummary, TransactionDTO
from app.utils.periods import Period


class DashboardService:
    def __init__(self, session: Session) -> None:
        self.transactions = TransactionRepository(session)

    def summary(self, user_id: int, period: Period) -> FinanceSummary:
        income, expense, count = self.transactions.summary(
            user_id,
            start_date=period.start,
            end_date=period.end,
        )
        breakdown = self.transactions.expense_breakdown(
            user_id,
            start_date=period.start,
            end_date=period.end,
        )
        return FinanceSummary(
            income=income,
            expense=expense,
            count=count,
            by_category=tuple(
                CategoryTotal(
                    category_id=category_id,
                    name=name,
                    total=total,
                    count=item_count,
                )
                for category_id, name, total, item_count in breakdown
            ),
        )

    def recent(self, user_id: int, limit: int = 5) -> list[TransactionDTO]:
        from app.schemas.user import TransactionFilter

        transactions = self.transactions.list_for_user(
            user_id,
            TransactionFilter(limit=max(1, min(limit, 20))),
        )
        return [TransactionDTO.from_entity(transaction) for transaction in transactions]

    def has_any(self, user_id: int) -> bool:
        return self.transactions.has_any(user_id)

    def has_transactions_in_range(self, user_id: int, start: date, end: date) -> bool:
        income, expense, count = self.transactions.summary(
            user_id,
            start_date=start,
            end_date=end,
        )
        return count > 0


__all__ = ["DashboardService"]
