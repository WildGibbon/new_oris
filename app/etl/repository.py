from sqlalchemy import func, insert, select
from sqlalchemy.orm import Session

from app.transaction.model import Transaction


class EtlRepository:
    def __init__(self, db: Session):
        self._db = db

    def get_existing_tx_ids(self) -> set[str]:
        return set(self._db.scalars(select(Transaction.tx_id)).all())

    def get_max_row_id(self) -> int:
        return self._db.scalar(select(func.coalesce(func.max(Transaction.row_id), -1)))

    def insert_transactions(self, rows: list[dict], batch_size: int = 5000) -> int:
        for i in range(0, len(rows), batch_size):
            self._db.execute(insert(Transaction), rows[i : i + batch_size])
        return len(rows)
