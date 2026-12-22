"""Bearer-authorized explicit bootstrap/read. No ownership or browser forwarding."""
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from travel_concierge_api.api.dependencies import get_session, require_permission
from travel_concierge_database.repositories.accounts import SqlAccountRepository
from travel_concierge_domain.accounts import bootstrap_account, read_account
from travel_concierge_security.identity import VerifiedPrincipal
from travel_concierge_shared.schemas.accounts import AccountBootstrapRequest, AccountQuery, AccountResponse
from travel_concierge_shared.schemas.errors import ErrorResponse

router = APIRouter(tags=["local accounts"])
errors = {status: {"model": ErrorResponse} for status in (401, 403, 405, 422, 500, 503)}
SessionDependency = Annotated[Session, Depends(get_session)]
BootstrapPrincipal = Annotated[VerifiedPrincipal, Depends(require_permission("account:bootstrap"))]
ReadPrincipal = Annotated[VerifiedPrincipal, Depends(require_permission("account:read"))]


@router.post("/api/v1/accounts", status_code=201, response_model=AccountResponse,
             responses={**errors, 200: {"model": AccountResponse}},
             description="Explicit account bootstrap with a verified Bearer access token and account:bootstrap scope.")
def post_account(principal: BootstrapPrincipal, body: AccountBootstrapRequest,
                 response: Response, session: SessionDependency,
                 query: Annotated[AccountQuery, Query()]) -> AccountResponse:
    with session.begin():
        created = bootstrap_account(SqlAccountRepository(session), principal.issuer, principal.subject)
        result = AccountResponse(id=created.account.id)
    response.status_code = 201 if created.created else 200
    response.headers["Location"] = "/api/v1/me"
    return result


@router.get("/api/v1/me", response_model=AccountResponse, responses=errors,
            description="Read only the caller's active account; requires a verified Bearer token and account:read scope.")
def get_account(principal: ReadPrincipal, session: SessionDependency,
                query: Annotated[AccountQuery, Query()]) -> AccountResponse:
    with session.begin():
        account = read_account(SqlAccountRepository(session), principal.issuer, principal.subject)
        result = AccountResponse(id=account.id)
    return result
