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
    page: int = 1,
):
    data = service.list_transactions(page=page)

    return templates.TemplateResponse(
        name="transaction_search.html",
        request=request,
        context=data,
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
):
    tickets = service.list_tickets()
    return templates.TemplateResponse(
        name="tickets.html",
        request=request,
        context={"tickets": tickets},
    )
