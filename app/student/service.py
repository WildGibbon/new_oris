from sqlalchemy import select
from sqlalchemy.orm import Session

from app.student.model import Student


def get_all_students(db: Session):
    return db.scalars(select(Student)).all()


def get_student(db: Session, student_id: int):
    return db.scalar(select(Student).where(Student.id == student_id))

def edit_student_by_id(
        db: Session,
        student_id: int,
        math: int,
        inf: int,
):
    student = db.scalar(select(Student).where(Student.id == student_id))
    student.math = math
    student.inf = inf

    db.commit()

