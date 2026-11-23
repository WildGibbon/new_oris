from http.client import HTTPException

import fastapi
from starlette.responses import RedirectResponse

from app.seed import seed
from app.student.dependencies import UnauthenticatedException, UnauthorizedException
from app.student.routes import router as student_router
from app.auth.routes import router as auth_router
from app.templates.templates import templates
from starlette.requests import Request
app = fastapi.FastAPI()
@app.get("/")
def root(request: Request):
    return templates.TemplateResponse(request=request, name="main.html")

@app.exception_handler(UnauthenticatedException)
def handle_exception(
        request: Request,
        exc: HTTPException
):
    return RedirectResponse(
        url="/login",
        status_code=302
    )

@app.exception_handler(UnauthorizedException)
def handle_exception(
        request: Request,
        exc: HTTPException
):
    return templates.TemplateResponse(
        name="unauthorized.html",
        request=request,
    )

@app.exception_handler(404)
def handle_exception(
        request: Request,
        exc: HTTPException
):
    return templates.TemplateResponse(
        name="not_found.html",
        request=request,
    )


app.include_router(student_router)
app.include_router(auth_router)
seed()
