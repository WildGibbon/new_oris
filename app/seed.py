from sqlalchemy import func

from app.database import SessionLocal, engine, Base
from app.auth.model import User
from hashlib import sha256

from app.student.model import Student


def seed():
    with SessionLocal() as db:
        Base.metadata.create_all(engine)
        users_count = db.scalar(func.count(User.id))

        if users_count == 0:
            seed_users = [
                User(name="DEBIL", password=sha256(b"123").hexdigest(), role="admin"),
                User(name="mudila", password=sha256(b"123").hexdigest(), role="moderator"),
                User(name="GAY", password=sha256(b"123").hexdigest(), role="user"),
            ]

            db.add_all(seed_users)
            db.commit()

        student_count = db.scalar(func.count(Student.id))

        if student_count == 0:
            seed_students = [
                Student(name="KALIVAN", inf=60, math=99),
                Student(name="DEBILYICH", inf=10, math=1),
                Student(name="ZADROT", inf=100, math=100),
            ]

            db.add_all(seed_students)
            db.commit()


if __name__ == "__main__":
    seed()