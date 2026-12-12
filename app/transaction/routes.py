from typing import Annotated

from fastapi import APIRouter, Depends, Form
from starlette.requests import Request
from starlette.responses import RedirectResponse

from app.auth.dependencies import require_min_role, require_session
from app.auth.model import User
from app.templates.templates import templates
from app.transaction.dependencies import TransactionServiceDep

router = APIRouter(dependencies=[Depends(require_session)])


@router.get("/transactions")
def search_transactions(
    request: Request,
    service: TransactionServiceDep,
    tx_id: str | None = None,
    page: int = 1,
):
    error = None
    if page < 1:
        page = 1
        error = "Page must be >= 1"

    clean_tx_id = tx_id.strip() if tx_id else ""
    if clean_tx_id:
        tx = service.get_transaction_optional(clean_tx_id)
        if tx is not None:
            return RedirectResponse(url=f"/transactions/{tx.tx_id}", status_code=303)
        error = f"'{clean_tx_id}' not found"

    data = service.list_transactions(page=page)

    return templates.TemplateResponse(
        name="transaction_search.html",
        request=request,
        context={
            **data,
            "tx_id": clean_tx_id,
            "error": error,
        },
    )


@router.get("/transactions/{tx_id}")
def get_transaction(
    request: Request,
    tx_id: str,
    service: TransactionServiceDep,
):
    tx = service.get_transaction(tx_id)
    ticket = service.get_ticket(tx_id)

    return templates.TemplateResponse(
        name="transaction_info.html",
        request=request,
        context={"tx": tx, "ticket": ticket},
    )


@router.get(
    path="/transactions/{tx_id}/ticket",
    dependencies=[Depends(require_min_role("moderator"))],
)
def get_transaction_ticket(
    request: Request,
    tx_id: str,
    service: TransactionServiceDep,
    error: str | None = None,
):
    tx = service.get_transaction(tx_id)
    ticket = service.require_ticket(tx_id)

    return templates.TemplateResponse(
        name="transaction_ticket.html",
        request=request,
        context={"tx": tx, "ticket": ticket, "error": error},
    )


@router.post("/api/transactions/{tx_id}/ticket")
def edit_transaction_ticket(
    tx_id: str,
    service: TransactionServiceDep,
    user: Annotated[User, Depends(require_min_role("moderator"))],
    comment: Annotated[str, Form()] = "",
    frozen: Annotated[bool, Form()] = False,
    flagged_fraud: Annotated[bool, Form()] = False,
):
    clean_comment = comment.strip()
    if len(clean_comment) > 500:
        return RedirectResponse(url=f"/transactions/{tx_id}/ticket?error=too_long", status_code=303)

    service.update_ticket(tx_id, flagged_fraud, frozen, clean_comment, user.id)
    return RedirectResponse(url=f"/transactions/{tx_id}", status_code=303)


@router.post("/api/transactions/{tx_id}/ticket/create")
def create_transaction_ticket(
    tx_id: str,
    service: TransactionServiceDep,
    user: Annotated[User, Depends(require_min_role("admin"))],
):
    service.get_transaction(tx_id)
    if service.get_ticket(tx_id) is None:
        service.create_ticket(tx_id, user.id)

    return RedirectResponse(url=f"/transactions/{tx_id}/ticket", status_code=303)


@router.post(
    path="/api/transactions/{tx_id}/ticket/delete",
    dependencies=[Depends(require_min_role("admin"))],
)
def delete_transaction_ticket(
    tx_id: str,
    service: TransactionServiceDep,
):
    service.delete_ticket(tx_id)
    return RedirectResponse(url=f"/transactions/{tx_id}", status_code=303)


@router.get("/tickets")
def list_tickets(
    request: Request,
    service: TransactionServiceDep,
    error: str | None = None,
):
    tickets = service.list_tickets()
    return templates.TemplateResponse(
        name="tickets.html",
        request=request,
        context={"tickets": tickets, "error": error},
    )


@router.post("/api/tickets/create")
def create_ticket_from_list(
    service: TransactionServiceDep,
    user: Annotated[User, Depends(require_min_role("admin"))],
    tx_id: Annotated[str, Form()] = "",
):
    clean_tx_id = tx_id.strip()
    if not clean_tx_id or len(clean_tx_id) > 50:
        return RedirectResponse(url="/tickets?error=bad_tx_id", status_code=303)

    try:
        service.create_ticket(clean_tx_id, user.id)
    except ValueError:
        return RedirectResponse(url="/tickets?error=error", status_code=303)

    return RedirectResponse(url=f"/transactions/{clean_tx_id}/ticket", status_code=303)


@router.get("/stats")
def get_stats(
    request: Request,
    service: TransactionServiceDep,
):
    return templates.TemplateResponse(
        name="stats.html",
        request=request,
        context={"stats": service.get_stats()},
    )
