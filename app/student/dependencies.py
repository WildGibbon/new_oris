from typing import Annotated

from fastapi import HTTPException, Depends
from sqlalchemy.orm import Session
from starlette.requests import Request

from app.auth.model import User
from app.auth.service import get_user_by_session
from app.database import get_db


class UnauthorizedException(Exception):
    pass

class UnauthenticatedException(Exception):
    pass

def get_user_require_session(
        request: Request,
        db: Annotated[Session, Depends(get_db)]
):
    user = get_user_by_session(db=db, session=request.cookies.get("session_id"))

    if user is None:
        raise UnauthenticatedException()

    return user

def require_min_role(role: str):
    privilege = {
        "user": 1,
        "moderator": 2,
        "admin": 3,
    }

    def wrapper(
            user: Annotated[User, Depends(get_user_require_session)]
    ):
        if privilege[user.role] < privilege[role]:
            raise UnauthorizedException

    return wrapper

