from typing import Annotated
from urllib.parse import quote

from fastapi import APIRouter, Form
from pydantic import ValidationError
from starlette.requests import Request
from starlette.responses import RedirectResponse

from app.auth.dependencies import AuthServiceDep
from app.auth.schema import AuthForm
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
    login: Annotated[str, Form()] = "",
    password: Annotated[str, Form()] = "",
):
    try:
        form = AuthForm(login=login, password=password)
    except ValidationError as exc:
        msg = quote(exc.errors()[0]["msg"])
        return RedirectResponse(url=f"/login?error={msg}", status_code=303)

    if not service.check_user_password(form.login, form.password):
        msg = quote("Invalid login or password")
        return RedirectResponse(url=f"/login?error={msg}", status_code=303)

    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="session_id", value=service.get_new_session(form.login), httponly=True)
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
    try:
        form = AuthForm(login=login, password=password)
        session_id = service.register(form.login, form.password)
      
    except ValidationError as exc:
        msg = quote(exc.errors()[0]["msg"])
        return RedirectResponse(url=f"/register?error={msg}", status_code=303)
    except ValueError as exc:
        msg = quote(str(exc))
        return RedirectResponse(url=f"/register?error={msg}", status_code=303)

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
