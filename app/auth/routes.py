from typing import Annotated

from fastapi import APIRouter, Form
from starlette.requests import Request
from starlette.responses import RedirectResponse

from app.auth.dependencies import AuthServiceDep
from app.templates.templates import templates

router = APIRouter()


def check_auth_input(login: str, password: str) -> str | None:
    if len(login) < 3 or len(login) > 50 or not login.replace("_", "").isalnum():
        return "bad_login"
    if len(password) < 3 or len(password) > 100 or not password.strip():
        return "bad_password"
    return None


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
    login: Annotated[str, Form()] = "",
    password: Annotated[str, Form()] = "",
):
    clean_login = login.strip()
    if check_auth_input(clean_login, password) or not service.check_user_password(clean_login, password):
        return RedirectResponse(url="/login?error=error", status_code=303)

    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="session_id", value=service.get_new_session(clean_login), httponly=True)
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
    login: Annotated[str, Form()] = "",
    password: Annotated[str, Form()] = "",
):
    clean_login = login.strip()
    error = check_auth_input(clean_login, password)
    if error:
        return RedirectResponse(url=f"/register?error={error}", status_code=303)

    try:
        session_id = service.register(clean_login, password)
    except ValueError:
        return RedirectResponse(url="/register?error=exists", status_code=303)

    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="session_id", value=session_id, httponly=True)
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
