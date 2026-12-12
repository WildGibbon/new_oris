from fastapi import FastAPI, HTTPException
from starlette.requests import Request
from starlette.responses import RedirectResponse

from app.auth.service import UnauthenticatedException, UnauthorizedException
from app.templates.templates import templates


def register_exception_handlers(app: FastAPI):
    @app.exception_handler(UnauthenticatedException)
    def handle_unauthenticated(
        request: Request,
        exc: Exception,
    ):
        return RedirectResponse(url="/login", status_code=302)

    @app.exception_handler(UnauthorizedException)
    def handle_unauthorized(
        request: Request,
        exc: Exception,
    ):
        return templates.TemplateResponse(
            name="unauthorized.html",
            request=request,
            status_code=403,
        )

    @app.exception_handler(404)
    def handle_not_found(
        request: Request,
        exc: HTTPException,
    ):
        return templates.TemplateResponse(
            name="not_found.html",
            request=request,
            status_code=404,
        )
