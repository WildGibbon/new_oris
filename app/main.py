from http.client import HTTPException

import fastapi
from starlette.responses import RedirectResponse

from app.seed import seed
from app.student.routes import router as student_router
from app.auth.routes import router as auth_router
from app.templates.templates import templates
from starlette.requests import Request
app = fastapi.FastAPI()
@app.get("/")
def root(request: Request):
    return templates.TemplateResponse(request=request, name="main.html")

@app.exception_handler(401)
def handle_exception(
        request: Request,
        exc: HTTPException
):
    return RedirectResponse(
        url="/login",
        status_code=302
    )

app.include_router(student_router)
app.include_router(auth_router)
seed()
