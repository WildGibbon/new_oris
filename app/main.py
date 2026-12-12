from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.requests import Request

from app.auth.dependencies import OptionalUserDep
from app.auth.model import Session as UserSession, User
from app.auth.routes import router as auth_router
from app.database import Base, engine
from app.etl.routes import router as etl_router
from app.exception_routes import register_exception_handlers
from app.templates.templates import templates
from app.transaction.model import Transaction, TransactionTicket
from app.transaction.routes import router as tx_router

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR))


@app.get("/")
def root(request: Request, user: OptionalUserDep):
    return templates.TemplateResponse(
        request=request,
        name="main.html",
        context={"user": user},
    )


register_exception_handlers(app)
app.include_router(auth_router)
app.include_router(tx_router)
app.include_router(etl_router)
