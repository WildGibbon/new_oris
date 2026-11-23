from typing import Annotated

from fastapi import HTTPException, Depends
from sqlalchemy.orm import Session
from starlette.requests import Request

from app.auth.service import get_user_by_session
from app.database import get_db


def get_user_require_session(
        request: Request,
        db: Annotated[Session, Depends(get_db)]
):
    user = get_user_by_session(db=db, session=request.cookies.get("session_id"))

    if user is None:
        raise HTTPException(
            status_code=401
        )

    return user