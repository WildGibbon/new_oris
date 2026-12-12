from typing import Protocol

from fastapi import HTTPException

from app.transaction.model import Transaction, TransactionTicket


class TransactionRepo(Protocol):
    def get_transactions(self, limit: int = 50, offset: int = 0) -> list[Transaction]:
        ...

    def count_transactions(self) -> int:
        ...

    def get_transaction_by_id(self, tx_id: str) -> Transaction | None:
        ...

    def get_stats(self) -> dict:
        ...

    def get_all_tickets(self) -> list[TransactionTicket]:
        ...

    def get_ticket_by_id(self, tx_id: str) -> TransactionTicket | None:
        ...

    def create_ticket(self, tx_id: str, edited_by: int | None) -> TransactionTicket:
        ...

    def update_ticket(
        self,
        ticket: TransactionTicket,
        flagged_fraud: bool,
        frozen: bool,
        comment: str,
        edited_by: int | None,
    ) -> None:
        ...

    def delete_ticket(self, tx_id: str) -> None:
        ...


class TransactionService:
    def __init__(self, repo: TransactionRepo):
        self._repo = repo

    def list_transactions(self, page: int = 1, per_page: int = 50) -> dict:
        total = self._repo.count_transactions()
        total_pages = max(1, (total + per_page - 1) // per_page)
        current_page = min(page, total_pages)
        offset = (current_page - 1) * per_page

        return {
            "transactions": self._repo.get_transactions(limit=per_page, offset=offset),
            "total": total,
            "page": current_page,
            "total_pages": total_pages,
        }

    def get_transaction_optional(self, tx_id: str) -> Transaction | None:
        return self._repo.get_transaction_by_id(tx_id)

    def get_transaction(self, tx_id: str) -> Transaction:
        tx = self._repo.get_transaction_by_id(tx_id)
        if tx is None:
            raise HTTPException(status_code=404)
        return tx

    def get_stats(self) -> dict:
        return self._repo.get_stats()

    def list_tickets(self) -> list[TransactionTicket]:
        return self._repo.get_all_tickets()

    def get_ticket(self, tx_id: str) -> TransactionTicket | None:
        return self._repo.get_ticket_by_id(tx_id)

    def require_ticket(self, tx_id: str) -> TransactionTicket:
        ticket = self._repo.get_ticket_by_id(tx_id)
        if ticket is None:
            raise HTTPException(status_code=404)
        return ticket

    def create_ticket(self, tx_id: str, user_id: int) -> TransactionTicket:
        if self._repo.get_transaction_by_id(tx_id) is None:
            raise ValueError(f"Transaction '{tx_id}' not found")
        if self._repo.get_ticket_by_id(tx_id) is not None:
            raise ValueError(f"Ticket for '{tx_id}' already exists")
        return self._repo.create_ticket(tx_id=tx_id, edited_by=user_id)

    def update_ticket(
        self,
        tx_id: str,
        flagged_fraud: bool,
        frozen: bool,
        comment: str,
        user_id: int,
    ) -> None:
        ticket = self.require_ticket(tx_id)
        self._repo.update_ticket(ticket, flagged_fraud, frozen, comment, user_id)

    def delete_ticket(self, tx_id: str) -> None:
        self.require_ticket(tx_id)
        self._repo.delete_ticket(tx_id)
