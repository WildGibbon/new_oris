from typing import Annotated

from fastapi import APIRouter, Form
from starlette.requests import Request
from starlette.responses import RedirectResponse

from app.auth.dependencies import AuthServiceDep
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
        context={"error": error},
    )


@router.post("/api/login")
def login(
    service: AuthServiceDep,
    login: Annotated[str | None, Form()] = None,
    password: Annotated[str | None, Form()] = None,
):
    if login is None or password is None or not service.check_user_password(login, password):
        return RedirectResponse(url="/login?error=error", status_code=303)

    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="session_id", value=service.get_new_session(login))
    return response


@router.get("/register")
def get_register(
    request: Request,
    error: str | None = None,
):
    return templates.TemplateResponse(
        name="register.html",
        request=request,
        context={"error": error},
    )


@router.post("/api/register")
def register(
    service: AuthServiceDep,
    login: Annotated[str | None, Form()] = None,
    password: Annotated[str | None, Form()] = None,
):
    if login is None or password is None or len(login.strip()) < 3 or len(password.strip()) < 3:
        return RedirectResponse(url="/register?error=error", status_code=303)

    try:
        session_id = service.register(login.strip(), password)
    except ValueError:
        return RedirectResponse(url="/register?error=exists", status_code=303)

    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="session_id", value=session_id)
    return response


@router.post("/api/logout")
def logout(
    service: AuthServiceDep,
    request: Request,
):
    response = RedirectResponse(url="/login", status_code=303)
    session_id = request.cookies.get("session_id")

    if session_id is None:
        return response

    service.delete_session(session_id)
    response.delete_cookie("session_id")
    return response
