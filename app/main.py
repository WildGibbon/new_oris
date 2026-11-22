from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

engine = create_engine("sqlite:///app.db", echo=True)

class Base(DeclarativeBase):
    pass

class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    math: Mapped[int]
    inf: Mapped[int]

Base.metadata.create_all(engine)

with Session(engine) as session:
    query = select(Student).where(Student.id == 1 or Student.id == 2)
    print(session.scalars(query).first())
