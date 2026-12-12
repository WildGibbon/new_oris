from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.auth.model import User
from app.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    tx_id: Mapped[str] = mapped_column(primary_key=True)
    row_id: Mapped[int] = mapped_column(index=True)
    step: Mapped[int] = mapped_column(index=True)
    type: Mapped[str] = mapped_column(index=True)
    amount: Mapped[float]
    name_orig: Mapped[str]
    name_dest: Mapped[str]
    is_fraud: Mapped[bool]


class TransactionTicket(Base):
    __tablename__ = "tickets"

    tx_id: Mapped[str] = mapped_column(
        ForeignKey("transactions.tx_id", ondelete="CASCADE"),
        primary_key=True,
    )
    edited_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        default=None,
    )
    flagged_fraud: Mapped[bool] = mapped_column(default=False)
    frozen: Mapped[bool] = mapped_column(default=False)
    comment: Mapped[str] = mapped_column(default="")

    transaction: Mapped[Transaction] = relationship()
    author: Mapped[User | None] = relationship()
