from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.transaction.model import Transaction


class EtlRepository:
    def __init__(self, db: Session):
        self._db = db

    def get_existing_tx_ids(self) -> set[str]:
        return set(self._db.scalars(select(Transaction.tx_id)).all())

    def get_max_row_id(self) -> int:
        return self._db.scalar(select(func.coalesce(func.max(Transaction.row_id), -1)))

    def add_transactions(self, transactions: list[Transaction]) -> int:
        self._db.add_all(transactions)
        return len(transactions)
