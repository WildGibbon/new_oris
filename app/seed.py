from hashlib import sha256

from sqlalchemy import func, select

from app.auth.model import Session as UserSession, User
from app.database import Base, SessionLocal, engine
from app.etl.repository import EtlRepository
from app.etl.service import DATA_DIR, EtlService
from app.transaction.model import Transaction, TransactionTicket


def seed():
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        users_count = db.scalar(select(func.count(User.id)))
        if users_count == 0:
            db.add_all(
                [
                    User(name="ainur", password=sha256(b"123").hexdigest(), role="admin"),
                    User(name="moder", password=sha256(b"123").hexdigest(), role="moderator"),
                    User(name="user", password=sha256(b"123").hexdigest(), role="user"),
                ]
            )
            db.flush()

        tx_count = db.scalar(select(func.count(Transaction.tx_id)))
        if tx_count == 0 and (DATA_DIR / "dataset_saml.csv").exists():
            etl = EtlService(EtlRepository(db))
            etl.import_from_folder("dataset_saml.csv")

        ticket_count = db.scalar(select(func.count(TransactionTicket.tx_id)))
        if ticket_count == 0:
            admin = db.scalar(select(User).where(User.name == "ainur"))
            admin_id = admin.id if admin else None
            sample_tx = db.scalar(select(Transaction).where(Transaction.tx_id == "TX_0"))
            if sample_tx is not None:
                db.add(
                    TransactionTicket(
                        tx_id=sample_tx.tx_id,
                        edited_by=admin_id,
                        flagged_fraud=True,
                        frozen=True,
                        comment="Suspicious deposit check",
                    )
                )

        db.commit()


if __name__ == "__main__":
    seed()
