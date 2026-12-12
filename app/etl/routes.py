from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile
from starlette.requests import Request
from starlette.responses import RedirectResponse

from app.auth.dependencies import require_min_role
from app.etl.dependencies import EtlServiceDep
from app.templates.templates import templates

router = APIRouter(dependencies=[Depends(require_min_role("admin"))])


@router.get("/etl")
def etl_page(
    request: Request,
    service: EtlServiceDep,
    msg: str | None = None,
    error: str | None = None,
    extracted: int | None = None,
    inserted: int | None = None,
    rejected: int | None = None,
):
    return templates.TemplateResponse(
        name="etl.html",
        request=request,
        context={
            "msg": msg,
            "error": error,
            "extracted": extracted,
            "inserted": inserted,
            "rejected": rejected,
            "sources": service.list_sources(),
        },
    )


@router.post("/api/etl/upload")
async def upload_file(
    service: EtlServiceDep,
    file: UploadFile = File(...),
):
    payload = await file.read()
    try:
        service.save_upload(file.filename, payload)
    except ValueError as exc:
        return RedirectResponse(url=f"/etl?error={exc}", status_code=303)

    return RedirectResponse(url="/etl?msg=uploaded", status_code=303)


@router.post("/api/etl/run")
def run_etl_pipeline(
    service: EtlServiceDep,
    source: Annotated[str, Form()] = "sample",
):
    path = service.resolve_source(source)
    try:
        result = service.run_etl(path)
    except Exception:
        return RedirectResponse(url="/etl?error=failed", status_code=303)

    return RedirectResponse(
        url=(
            f"/etl?msg=finished"
            f"&extracted={result['extracted']}"
            f"&inserted={result['inserted']}"
            f"&rejected={result['rejected']}"
        ),
        status_code=303,
    )
