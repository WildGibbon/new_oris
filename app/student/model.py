from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.database import Base


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    math: Mapped[int]
    inf: Mapped[int]

