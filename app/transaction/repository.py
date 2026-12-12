from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, joinedload

from app.transaction.model import Transaction, TransactionTicket


class TransactionOrmRepository:
    def __init__(self, db: Session):
        self._db = db

    def get_transactions(
        self,
        tx_type: str | None = None,
        fraud_only: bool = False,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Transaction]:
        query = select(Transaction)
        if tx_type:
            query = query.where(Transaction.type == tx_type)
        if fraud_only:
            query = query.where(Transaction.is_fraud == True)
        query = query.order_by(Transaction.row_id).limit(limit).offset(offset)
        return list(self._db.scalars(query).all())

    def count_transactions(
        self,
        tx_type: str | None = None,
        fraud_only: bool = False,
    ) -> int:
        query = select(func.count()).select_from(Transaction)
        if tx_type:
            query = query.where(Transaction.type == tx_type)
        if fraud_only:
            query = query.where(Transaction.is_fraud == True)
        return self._db.scalar(query) or 0

    def get_transaction_by_id(self, tx_id: str) -> Transaction | None:
        return self._db.scalar(select(Transaction).where(Transaction.tx_id == tx_id))

    def get_types(self) -> list[str]:
        query = select(Transaction.type).distinct().order_by(Transaction.type)
        return list(self._db.scalars(query).all())

    def get_stats(self) -> dict:
        total_count, total_amount = self._db.execute(
            select(
                func.count(Transaction.tx_id),
                func.coalesce(func.sum(Transaction.amount), 0.0),
            )
        ).one()

        fraud_count = (
            self._db.scalar(
                select(func.count(Transaction.tx_id)).where(Transaction.is_fraud == True)
            )
            or 0
        )

        tickets_count = self._db.scalar(select(func.count(TransactionTicket.tx_id))) or 0

        frozen_count, frozen_amount = self._db.execute(
            select(
                func.count(TransactionTicket.tx_id),
                func.coalesce(func.sum(Transaction.amount), 0.0),
            )
            .join(Transaction, TransactionTicket.tx_id == Transaction.tx_id)
            .where(TransactionTicket.frozen == True)
        ).one()

        type_rows = self._db.execute(
            select(
                Transaction.type,
                func.count(Transaction.tx_id),
                func.coalesce(func.sum(Transaction.amount), 0.0),
            )
            .group_by(Transaction.type)
            .order_by(func.count(Transaction.tx_id).desc())
        ).all()

        return {
            "total_count": total_count or 0,
            "total_amount": round(float(total_amount or 0.0), 2),
            "fraud_count": fraud_count,
            "fraud_percent": round(fraud_count / total_count * 100, 2) if total_count else 0.0,
            "tickets_count": tickets_count,
            "frozen_count": frozen_count or 0,
            "frozen_amount": round(float(frozen_amount or 0.0), 2),
            "by_type": [
                {"type": t, "count": cnt, "amount": round(float(amt), 2)}
                for t, cnt, amt in type_rows
            ],
        }

    def get_all_tickets(self, frozen_only: bool = False) -> list[TransactionTicket]:
        query = (
            select(TransactionTicket)
            .options(
                joinedload(TransactionTicket.transaction),
                joinedload(TransactionTicket.author),
            )
            .order_by(TransactionTicket.tx_id)
        )
        if frozen_only:
            query = query.where(TransactionTicket.frozen == True)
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

    def create_ticket(
        self,
        tx_id: str,
        flagged_fraud: bool,
        frozen: bool,
        comment: str,
        edited_by: int | None,
    ) -> TransactionTicket:
        ticket = TransactionTicket(
            tx_id=tx_id,
            flagged_fraud=flagged_fraud,
            frozen=frozen,
            comment=comment,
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
