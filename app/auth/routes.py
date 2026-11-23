from typing import Annotated

from fastapi import APIRouter, Depends, Form, Query, HTTPException
from sqlalchemy.orm import Session
from starlette.requests import Request
from starlette.responses import RedirectResponse

from app.auth.service import get_user, get_new_session, get_user_by_session, logout_by_session
from app.database import get_db
from app.templates.templates import templates

router = APIRouter()


@router.get("/login")
def get_login(
        request: Request,
        error: str | None = None,
):
    return templates.TemplateResponse(
        name="login.html",
        request=request,
        context={
            "error": error
        }
    )

@router.post("/api/login")
def login(
        db: Annotated[Session, Depends(get_db)],
        login: Annotated[str, Form()],
        password: Annotated[str, Form()],
):
    user = get_user(db, login, password)

    if not user:
        return RedirectResponse(
            url="/login?error=error",
            status_code=303,
        )

    response = RedirectResponse(
        url="/",
        status_code=303,
    )

    response.set_cookie(key="session_id", value=get_new_session(db, user))

    return response

@router.post("/api/logout")
def logout(
        db: Annotated[Session, Depends(get_db)],
        request: Request,
):
    logout_by_session(db, request.cookies.get("session_id"))

    return RedirectResponse(
        url="/login",
        status_code=302
    )