from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session
from starlette.requests import Request

from app.auth.model import User
from app.auth.repository import AuthRepository
from app.auth.service import AuthRepo, AuthService
from app.database import get_db


def create_repository(db: Annotated[Session, Depends(get_db)]):
    return AuthRepository(db)


AuthRepositoryDep = Annotated[AuthRepo, Depends(create_repository)]


def create_service(repo: AuthRepositoryDep):
    return AuthService(repo)


AuthServiceDep = Annotated[AuthService, Depends(create_service)]


def require_session(request: Request, service: AuthServiceDep):
    return service.get_user_require_session(request.cookies.get("session_id"))


RequireSessionUserDep = Annotated[User, Depends(require_session)]


def optional_session(request: Request, service: AuthServiceDep):
    return service.get_user_optional(request.cookies.get("session_id"))


OptionalUserDep = Annotated[User | None, Depends(optional_session)]


def require_min_role(role: str):
    def handler(user: RequireSessionUserDep, service: AuthServiceDep):
        service.require_min_role(user, role)
        return user

    return handler
