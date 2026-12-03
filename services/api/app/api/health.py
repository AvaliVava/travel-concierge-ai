"""Liveness and read-only database/schema readiness probes."""
from typing import Annotated

from fastapi import APIRouter, Depends, Request

from travel_concierge_api.api.dependencies import ReadinessProbe, get_readiness_probe, get_resources
from travel_concierge_api.middleware.errors import error_response
from travel_concierge_database.session import DatabaseResources
from travel_concierge_shared.schemas.errors import ErrorResponse
from travel_concierge_shared.schemas.health import LivenessResponse, ReadinessResponse

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live", response_model=LivenessResponse, responses={503: {"model": ErrorResponse}})
def liveness(request: Request):
    if not request.app.state.started:
        return error_response(request, 503, "not_ready", "Application has not started.")
    return LivenessResponse()


@router.get("/ready", response_model=ReadinessResponse, responses={503: {"model": ErrorResponse}})
def readiness(
    request: Request,
    resources: Annotated[DatabaseResources | None, Depends(get_resources)],
    probe: Annotated[ReadinessProbe, Depends(get_readiness_probe)],
):
    try:
        ready = resources is not None and probe(resources) is True
    except Exception:
        ready = False
    if not ready:
        return error_response(request, 503, "not_ready", "Backing resources are not ready.")
    return ReadinessResponse()
