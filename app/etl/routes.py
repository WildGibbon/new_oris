from fastapi import APIRouter, Depends, UploadFile
from starlette.requests import Request
from starlette.responses import RedirectResponse

from app.auth.dependencies import require_min_role
from app.etl.dependencies import EtlServiceDep
from app.templates.templates import templates

router = APIRouter(dependencies=[Depends(require_min_role("admin"))])


@router.get("/etl")
def etl_page(
    request: Request,
    inserted: int | None = None,
    error: str | None = None,
):
    return templates.TemplateResponse(
        name="etl.html",
        request=request,
        context={"inserted": inserted, "error": error},
    )


@router.post("/api/etl/upload")
def upload_file(
    service: EtlServiceDep,
    file: UploadFile,
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        return RedirectResponse(url="/etl?error=notcsv", status_code=303)

    try:
        inserted = service.import_csv(file.file)
    except Exception:
        return RedirectResponse(url="/etl?error=error", status_code=303)

    return RedirectResponse(url=f"/etl?inserted={inserted}", status_code=303)
