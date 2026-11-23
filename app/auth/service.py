import hashlib
import secrets

from sqlalchemy import select, delete
from sqlalchemy.orm import Session as OrmSession

from app.auth.model import User, Session as UserSession


def get_user(
        db: OrmSession,
        login: str,
        password: str,
):
    crypto_password = hashlib.sha256(password.encode()).hexdigest()
    query = select(User).where(User.name == login, User.password == crypto_password)

    return db.scalar(query)


def get_new_session(db: OrmSession, user: User):
    hash = secrets.token_hex(16)
    session = UserSession(id=hash, user_id=user.id)
    db.add(session)
    db.commit()

    return hash

def get_user_by_session(db: OrmSession, session: str | None):
    query = select(User).join(UserSession).where(UserSession.id == session)

    return db.scalar(query)

def logout_by_session(db: OrmSession, session_id: str | None):
    db.execute(delete(UserSession).where(UserSession.id == session_id))
    db.commit()
