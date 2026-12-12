from typing import Annotated
from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Form, UploadFile
from starlette.requests import Request
from starlette.responses import RedirectResponse

from app.auth.dependencies import require_min_role
from app.etl.dependencies import EtlServiceDep
from app.templates.templates import templates

router = APIRouter(dependencies=[Depends(require_min_role("admin"))])


@router.get("/etl")
def get_etl(
    request: Request,
    service: EtlServiceDep,
    inserted: int | None = None,
    skipped_existing: int | None = None,
    skipped_invalid: int | None = None,
    error: str | None = None,
):
    return templates.TemplateResponse(
        name="etl.html",
        request=request,
        context={
            "files": service.list_csv_files(),
            "inserted": inserted,
            "skipped_existing": skipped_existing,
            "skipped_invalid": skipped_invalid,
            "error": error,
        },
    )


@router.post("/api/etl/folder")
def run_folder_etl(
    service: EtlServiceDep,
    filename: Annotated[str, Form()] = "",
):
    try:
        result = service.import_from_folder(filename)
    except ValueError as exc:
        msg = quote(str(exc))
        return RedirectResponse(url=f"/etl?error={msg}", status_code=303)

    return RedirectResponse(
        url=(
            f"/etl?inserted={result['inserted']}"
            f"&skipped_existing={result['skipped_existing']}"
            f"&skipped_invalid={result['skipped_invalid']}"
        ),
        status_code=303,
    )


@router.post("/api/etl/upload")
async def run_upload_etl(
    service: EtlServiceDep,
    file: UploadFile = File(...),
):
    content = await file.read()
    try:
        result = service.import_upload(file.filename or "", content)
    except ValueError as exc:
        msg = quote(str(exc))
        return RedirectResponse(url=f"/etl?error={msg}", status_code=303)

    return RedirectResponse(
        url=(
            f"/etl?inserted={result['inserted']}"
            f"&skipped_existing={result['skipped_existing']}"
            f"&skipped_invalid={result['skipped_invalid']}"
        ),
        status_code=303,
    )
