from sqlalchemy import delete, select
from sqlalchemy.orm import Session as OrmSession

from app.auth.model import Session as UserSession, User


class AuthRepository:
    def __init__(self, db: OrmSession):
        self._db = db

    def get_user_by_login(self, login: str | None) -> User | None:
        if not login:
            return None
        return self._db.scalar(select(User).where(User.name == login))

    def create_user(self, name: str, password_hash: str, role: str = "user") -> User:
        user = User(name=name, password=password_hash, role=role)
        self._db.add(user)
        self._db.flush()
        return user

    def insert_session(self, user_id: int, session_id: str) -> None:
        self._db.add(UserSession(id=session_id, user_id=user_id))

    def get_user_by_session(self, session_id: str | None) -> User | None:
        if not session_id:
            return None
        query = select(User).join(UserSession).where(UserSession.id == session_id)
        return self._db.scalar(query)

    def delete_session(self, session_id: str) -> None:
        self._db.execute(delete(UserSession).where(UserSession.id == session_id))
