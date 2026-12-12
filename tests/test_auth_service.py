import pytest

from app.auth.model import User
from app.auth.service import AuthService, UnauthenticatedException, UnauthorizedException


class MockAuthRepo:
    def __init__(self):
        self.users = {}
        self.sessions = {}

    def get_user_by_login(self, login):
        return self.users.get(login)

    def create_user(self, name, password_hash, role="user"):
        user = User(id=len(self.users) + 1, name=name, password=password_hash, role=role)
        self.users[name] = user
        return user

    def insert_session(self, user_id, session_id):
        for user in self.users.values():
            if user.id == user_id:
                self.sessions[session_id] = user

    def get_user_by_session(self, session_id):
        return self.sessions.get(session_id)

    def delete_session(self, session_id):
        self.sessions.pop(session_id, None)


def test_register_and_login():
    service = AuthService(MockAuthRepo())
    token = service.register("ainur", "123")

    assert service.get_user_require_session(token).name == "ainur"
    assert service.check_user_password("ainur", "123") is True


def test_wrong_password():
    service = AuthService(MockAuthRepo())
    service.register("ainur", "123")

    assert service.check_user_password("ainur", "000") is False


def test_register_duplicate():
    service = AuthService(MockAuthRepo())
    service.register("ainur", "123")

    with pytest.raises(ValueError):
        service.register("ainur", "123")


def test_logout_deletes_session():
    service = AuthService(MockAuthRepo())
    token = service.register("ainur", "123")
    service.delete_session(token)

    with pytest.raises(UnauthenticatedException):
        service.get_user_require_session(token)


def test_require_min_role():
    service = AuthService(MockAuthRepo())
    user = User(id=1, name="u", password="x", role="user")
    admin = User(id=2, name="a", password="x", role="admin")

    service.require_min_role(admin, "moderator")
    with pytest.raises(UnauthorizedException):
        service.require_min_role(user, "moderator")
