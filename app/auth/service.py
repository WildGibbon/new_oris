from hashlib import sha256
import secrets
from typing import Protocol

from app.auth.model import User


class UnauthorizedException(Exception):
    pass


class UnauthenticatedException(Exception):
    pass


class AuthRepo(Protocol):
    def get_user_by_login(self, login: str | None) -> User | None:
        ...

    def create_user(self, name: str, password_hash: str, role: str = "user") -> User:
        ...

    def insert_session(self, user_id: int, session_id: str) -> None:
        ...

    def get_user_by_session(self, session_id: str | None) -> User | None:
        ...

    def delete_session(self, session_id: str) -> None:
        ...


class AuthService:
    def __init__(self, repo: AuthRepo):
        self._repo = repo

    def _hash_password(self, password: str) -> str:
        return sha256(password.encode()).hexdigest()

    def check_user_password(self, login: str, password: str) -> bool:
        user = self._repo.get_user_by_login(login)
        if user is None:
            return False
        return user.password == self._hash_password(password)

    def register(self, login: str, password: str) -> str:
        if self._repo.get_user_by_login(login) is not None:
            raise ValueError("User already exists")

        user = self._repo.create_user(login, self._hash_password(password), role="user")
        session_token = secrets.token_hex(16)
        self._repo.insert_session(user.id, session_token)

        return session_token

    def get_new_session(self, login: str) -> str:
        user = self._repo.get_user_by_login(login)
        session_token = secrets.token_hex(16)
        self._repo.insert_session(user.id, session_token)

        return session_token

    def delete_session(self, session_token: str) -> None:
        self._repo.delete_session(session_token)

    def get_user_require_session(self, session_id: str | None) -> User:
        user = self._repo.get_user_by_session(session_id)

        if user is None:
            raise UnauthenticatedException()

        return user

    def get_user_optional(self, session_id: str | None) -> User | None:
        return self._repo.get_user_by_session(session_id)

    def require_min_role(self, user: User, role: str) -> None:
        privilege = {
            "user": 1,
            "moderator": 2,
            "admin": 3,
        }
        if privilege.get(user.role, 0) < privilege[role]:
            raise UnauthorizedException()
