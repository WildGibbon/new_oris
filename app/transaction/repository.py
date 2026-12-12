from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, joinedload

from app.transaction.model import Transaction, TransactionTicket


class TransactionOrmRepository:
    def __init__(self, db: Session):
        self._db = db

    def get_transactions(self, limit: int = 50, offset: int = 0) -> list[Transaction]:
        query = select(Transaction).order_by(Transaction.row_id).limit(limit).offset(offset)
        return list(self._db.scalars(query).all())

    def count_transactions(self) -> int:
        return self._db.scalar(select(func.count()).select_from(Transaction)) or 0

    def get_transaction_by_id(self, tx_id: str) -> Transaction | None:
        return self._db.scalar(select(Transaction).where(Transaction.tx_id == tx_id))

    def get_all_tickets(self) -> list[TransactionTicket]:
        query = (
            select(TransactionTicket)
            .options(
                joinedload(TransactionTicket.transaction),
                joinedload(TransactionTicket.author),
            )
            .order_by(TransactionTicket.tx_id)
        )
        return list(self._db.scalars(query).all())

    def get_ticket_by_id(self, tx_id: str) -> TransactionTicket | None:
        query = (
            select(TransactionTicket)
            .options(
                joinedload(TransactionTicket.transaction),
                joinedload(TransactionTicket.author),
            )
            .where(TransactionTicket.tx_id == tx_id)
        )
        return self._db.scalar(query)

    def create_ticket(self, tx_id: str, edited_by: int | None) -> TransactionTicket:
        ticket = TransactionTicket(
            tx_id=tx_id,
            flagged_fraud=False,
            frozen=False,
            comment="",
            edited_by=edited_by,
        )
        self._db.add(ticket)
        return ticket

    def update_ticket(
        self,
        ticket: TransactionTicket,
        flagged_fraud: bool,
        frozen: bool,
        comment: str,
        edited_by: int | None,
    ) -> None:
        ticket.flagged_fraud = flagged_fraud
        ticket.frozen = frozen
        ticket.comment = comment
        ticket.edited_by = edited_by

    def delete_ticket(self, tx_id: str) -> None:
        self._db.execute(delete(TransactionTicket).where(TransactionTicket.tx_id == tx_id))
