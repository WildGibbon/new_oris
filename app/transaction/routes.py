from typing import Annotated
from urllib.parse import quote

from fastapi import APIRouter, Depends, Form
from pydantic import ValidationError
from starlette.requests import Request
from starlette.responses import RedirectResponse

from app.auth.dependencies import require_min_role, require_session
from app.auth.model import User
from app.templates.templates import templates
from app.transaction.dependencies import TransactionServiceDep
from app.transaction.schema import (
    TicketCreateSchema,
    TicketUpdateSchema,
    TransactionFilterSchema,
)

router = APIRouter(dependencies=[Depends(require_session)])


@router.get("/transactions")
def search_transactions(
    request: Request,
    service: TransactionServiceDep,
    tx_id: str | None = None,
    tx_type: str | None = None,
    fraud_only: bool = False,
    page: int = 1,
):
    error = None
    try:
        filters = TransactionFilterSchema(
            tx_id=tx_id,
            tx_type=tx_type,
            fraud_only=fraud_only,
            page=page,
        )
    except ValidationError as exc:
        filters = TransactionFilterSchema(tx_id=tx_id, tx_type=tx_type, fraud_only=fraud_only)
        error = exc.errors()[0]["msg"]

    if filters.tx_id:
        tx = service.get_transaction_optional(filters.tx_id)
        if tx is not None:
            return RedirectResponse(url=f"/transactions/{tx.tx_id}", status_code=303)
        error = f"'{filters.tx_id}' not found"

    data = service.list_transactions(
        tx_type=filters.tx_type,
        fraud_only=filters.fraud_only,
        page=filters.page,
    )

    return templates.TemplateResponse(
        name="transaction_search.html",
        request=request,
        context={
            **data,
            "tx_id": filters.tx_id or "",
            "tx_type": filters.tx_type or "",
            "fraud_only": filters.fraud_only,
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


@router.get("/tickets")
def list_tickets(
    request: Request,
    service: TransactionServiceDep,
    frozen_only: bool = False,
    error: str | None = None,
):
    tickets = service.list_tickets(frozen_only=frozen_only)
    return templates.TemplateResponse(
        name="tickets.html",
        request=request,
        context={
            "tickets": tickets,
            "frozen_only": frozen_only,
            "error": error,
        },
    )


@router.get("/tickets/{tx_id}")
def get_ticket(
    request: Request,
    tx_id: str,
    service: TransactionServiceDep,
):
    ticket = service.require_ticket(tx_id)
    return templates.TemplateResponse(
        name="ticket_info.html",
        request=request,
        context={"ticket": ticket},
    )


@router.get(
    path="/tickets/{tx_id}/edit",
    dependencies=[Depends(require_min_role("moderator"))],
)
def get_ticket_edit(
    request: Request,
    tx_id: str,
    service: TransactionServiceDep,
    error: str | None = None,
):
    ticket = service.require_ticket(tx_id)
    return templates.TemplateResponse(
        name="ticket_edit.html",
        request=request,
        context={"ticket": ticket, "error": error},
    )


@router.post("/api/tickets")
def create_ticket(
    service: TransactionServiceDep,
    user: Annotated[User, Depends(require_min_role("moderator"))],
    tx_id: Annotated[str, Form()] = "",
    flagged_fraud: Annotated[bool, Form()] = False,
    frozen: Annotated[bool, Form()] = False,
    comment: Annotated[str, Form()] = "",
):
    try:
        form = TicketCreateSchema(
            tx_id=tx_id,
            flagged_fraud=flagged_fraud,
            frozen=frozen,
            comment=comment,
        )
        service.create_ticket(
            tx_id=form.tx_id,
            flagged_fraud=form.flagged_fraud,
            frozen=form.frozen,
            comment=form.comment,
            user_id=user.id,
        )
    except ValidationError as exc:
        msg = quote(exc.errors()[0]["msg"])
        return RedirectResponse(url=f"/tickets?error={msg}", status_code=303)
    except ValueError as exc:
        msg = quote(str(exc))
        return RedirectResponse(url=f"/tickets?error={msg}", status_code=303)

    return RedirectResponse(url=f"/tickets/{form.tx_id}", status_code=303)


@router.post("/api/tickets/{tx_id}/edit")
def edit_ticket(
    tx_id: str,
    service: TransactionServiceDep,
    user: Annotated[User, Depends(require_min_role("moderator"))],
    flagged_fraud: Annotated[bool, Form()] = False,
    frozen: Annotated[bool, Form()] = False,
    comment: Annotated[str, Form()] = "",
):
    try:
        form = TicketUpdateSchema(
            flagged_fraud=flagged_fraud,
            frozen=frozen,
            comment=comment,
        )
    except ValidationError as exc:
        msg = quote(exc.errors()[0]["msg"])
        return RedirectResponse(url=f"/tickets/{tx_id}/edit?error={msg}", status_code=303)

    service.update_ticket(
        tx_id=tx_id,
        flagged_fraud=form.flagged_fraud,
        frozen=form.frozen,
        comment=form.comment,
        user_id=user.id,
    )
    return RedirectResponse(url=f"/tickets/{tx_id}", status_code=303)


@router.post(
    path="/api/tickets/{tx_id}/delete",
    dependencies=[Depends(require_min_role("admin"))],
)
def delete_ticket(
    tx_id: str,
    service: TransactionServiceDep,
):
    service.delete_ticket(tx_id)
    return RedirectResponse(url="/tickets", status_code=303)
