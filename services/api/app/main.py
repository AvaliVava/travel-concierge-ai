"""Explicit application factory; importing this module performs no setup."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from pydantic_settings import SettingsError
from starlette.exceptions import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from travel_concierge_api.api.dependencies import AppDependencies
from travel_concierge_api.api.health import router
from travel_concierge_api.api.v1.trips import router as trips_router
from travel_concierge_api.api.v1.accounts import router as accounts_router
from travel_concierge_api.lifespan import lifespan
from travel_concierge_api.middleware.errors import http_error_handler, validation_error_handler, database_error_handler
from travel_concierge_api.middleware.request_context import RequestContextMiddleware
from travel_concierge_shared.config import Settings
from travel_concierge_shared.exceptions import ConfigurationError
from travel_concierge_domain.accounts import AccountDisabled, AccountRequired
from travel_concierge_api.middleware.errors import account_error_handler


def create_app(
    settings: Settings | None = None, *,
    dependencies: AppDependencies | None = None, env_file: Path | None = None,
) -> FastAPI:
    if settings is not None and env_file is not None:
        raise ConfigurationError("Supply settings or an explicit environment file, not both.")
    try:
        validated = Settings.model_validate(settings) if settings is not None else Settings(_env_file=env_file)
    except (ValidationError, SettingsError, ValueError, OSError):
        raise ConfigurationError("Invalid local API configuration.") from None
    app = FastAPI(
        title="Travel Concierge API Foundation",
        version="0.1.0",
        description="Local account bootstrap/read with Bearer authentication. Synthetic trip routes remain anonymous and have no ownership enforcement. Use synthetic data on loopback only.",
        lifespan=lifespan,
        redoc_url=None,
        debug=False,
    )
    app.state.settings = validated
    app.state.dependencies = dependencies or AppDependencies()
    app.state.resources = None
    app.state.started = False
    app.add_middleware(RequestContextMiddleware)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(HTTPException, http_error_handler)
    app.add_exception_handler(SQLAlchemyError, database_error_handler)
    app.add_exception_handler(AccountRequired, account_error_handler)
    app.add_exception_handler(AccountDisabled, account_error_handler)
    app.include_router(router)
    app.include_router(trips_router)
    app.include_router(accounts_router)
    return app
