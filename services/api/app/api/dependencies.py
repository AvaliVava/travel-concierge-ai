"""Injectable process resources, real readiness and fresh request sessions."""
from collections.abc import Callable, Iterator
from dataclasses import dataclass

from fastapi import HTTPException, Request
from sqlalchemy.orm import Session

from travel_concierge_database.session import DatabaseResources, create_database_resources
from travel_concierge_database.readiness import database_ready
from travel_concierge_shared.config import Settings

ReadinessProbe = Callable[[DatabaseResources], bool]


@dataclass(frozen=True)
class AppDependencies:
    resource_factory: Callable[[Settings], DatabaseResources] = create_database_resources
    readiness_probe: ReadinessProbe = database_ready


def get_resources(request: Request) -> DatabaseResources | None:
    return request.app.state.resources


def get_readiness_probe(request: Request) -> ReadinessProbe:
    return request.app.state.dependencies.readiness_probe


def get_session(request: Request) -> Iterator[Session]:
    """Each request owns its session; cleanup never commits a write."""
    resources = get_resources(request)
    if resources is None:
        raise HTTPException(status_code=503)
    session = resources.session_factory()
    try:
        yield session
    finally:
        try:
            session.rollback()
        finally:
            session.close()
