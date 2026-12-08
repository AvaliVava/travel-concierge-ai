"""Injectable process resources, real readiness and fresh request sessions."""
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from travel_concierge_database.session import DatabaseResources, create_database_resources
from travel_concierge_database.readiness import database_ready
from travel_concierge_shared.config import Settings
from travel_concierge_security.identity import (
    AccessTokenVerifier, BUSINESS_PERMISSIONS, InvalidAccessToken,
    VerificationConfigurationError, VerifiedPrincipal,
)

ReadinessProbe = Callable[[DatabaseResources], bool]


@dataclass(frozen=True)
class AppDependencies:
    resource_factory: Callable[[Settings], DatabaseResources] = create_database_resources
    readiness_probe: ReadinessProbe = database_ready
    access_token_verifier: AccessTokenVerifier | None = None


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


def get_verified_principal(request: Request) -> VerifiedPrincipal:
    """Bearer header only. No cookie/query fallback or automatic account bootstrap."""
    headers = request.headers.getlist("authorization")
    if len(headers) != 1:
        raise HTTPException(status_code=401)
    scheme, separator, token = headers[0].partition(" ")
    if (scheme.lower() != "bearer" or not separator or not token
            or not token.isascii() or any(c.isspace() for c in token) or "," in token):
        raise HTTPException(status_code=401)
    verifier = request.app.state.dependencies.access_token_verifier
    if verifier is None:
        raise VerificationConfigurationError()
    try:
        return verifier.verify(token)
    except InvalidAccessToken:
        raise HTTPException(status_code=401) from None


def require_permission(permission: str):
    """An exact approved business permission; openid is never business authority."""
    if not isinstance(permission, str) or permission not in BUSINESS_PERMISSIONS:
        raise VerificationConfigurationError()

    def permitted(principal: Annotated[VerifiedPrincipal, Depends(get_verified_principal)]) -> VerifiedPrincipal:
        if not principal.has_permission(permission):
            raise HTTPException(status_code=403)
        return principal

    return permitted
