"""Local synthetic demonstration without authentication or ownership enforcement."""
from dataclasses import asdict
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from travel_concierge_api.api.dependencies import get_session
from travel_concierge_database.repositories.trips import TripDraftRepository
from travel_concierge_domain.trips import create_draft
from travel_concierge_shared.schemas.errors import ErrorResponse
from travel_concierge_shared.schemas.trips import TripDraftCreate, TripDraftResponse

router = APIRouter(prefix="/api/v1/trips", tags=["synthetic trip drafts"])
errors = {status: {"model": ErrorResponse} for status in (404, 405, 422, 500, 503)}
SessionDependency = Annotated[Session, Depends(get_session)]


@router.post("", status_code=201, response_model=TripDraftResponse, responses=errors,
             description="Local synthetic persistence demonstration; no identity or ownership enforcement.")
def post_trip(body: TripDraftCreate, response: Response, session: SessionDependency) -> TripDraftResponse:
    with session.begin():
        draft = create_draft(TripDraftRepository(session), body.label)
        result = TripDraftResponse(**asdict(draft))
    # Transaction context has committed successfully before HTTP success.
    response.headers["Location"] = f"/api/v1/trips/{result.id}"
    return result


@router.get("/{trip_id}", response_model=TripDraftResponse, responses=errors,
            description="Read a synthetic local draft by UUID; no identity or ownership enforcement.")
def get_trip(trip_id: UUID, session: SessionDependency) -> TripDraftResponse:
    with session.begin():
        draft = TripDraftRepository(session).get(trip_id)
        if draft is None:
            raise HTTPException(status_code=404)
        return TripDraftResponse(**asdict(draft))
