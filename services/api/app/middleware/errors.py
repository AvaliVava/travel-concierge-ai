"""Project safe error projection. Never serialize raw validation dictionaries."""
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from sqlalchemy.exc import DBAPIError, InterfaceError, OperationalError, SQLAlchemyError, TimeoutError

from travel_concierge_shared.schemas.errors import ErrorBody, ErrorDetail, ErrorResponse
from travel_concierge_domain.accounts import AccountDisabled, AccountRequired

SAFE_LOCATIONS = {"body", "query", "path", "header", "cookie", "label", "trip_id"}
SAFE_REASONS = {
    "missing", "string_type", "string_too_short", "string_too_long", "extra_forbidden",
    "json_invalid", "uuid_parsing", "uuid_type", "model_attributes_type",
    "model_type", "datetime_parsing", "timezone_aware", "value_error",
}


def error_response(
    request: Request, status: int, code: str, message: str,
    details: list[ErrorDetail] | None = None, headers: dict[str, str] | None = None,
) -> JSONResponse:
    request.state.error_category = code
    body = ErrorResponse(
        error=ErrorBody(code=code, message=message, details=details or []),
        request_id=request.state.request_id,
    )
    return JSONResponse(body.model_dump(mode="json"), status_code=status, headers=headers)


async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    details = [
        ErrorDetail(
            location=[
                part if isinstance(part, int) or part in SAFE_LOCATIONS else "field"
                for part in error.get("loc", ())
            ],
            reason=error["type"] if error.get("type") in SAFE_REASONS else "invalid_value",
        )
        for error in exc.errors()
    ]
    return error_response(request, 422, "validation_error", "Request validation failed.", details)


async def http_error_handler(request: Request, exc: HTTPException) -> JSONResponse:
    code, message = {
        401: ("authentication_required", "Authentication required."),
        403: ("permission_denied", "Permission denied."),
        404: ("not_found", "Resource not found."),
        405: ("method_not_allowed", "Method not allowed."),
        503: ("database_unavailable", "Service unavailable."),
    }.get(exc.status_code, ("internal_error", "Request failed."))
    headers = {"Allow": exc.headers["Allow"]} if exc.headers and "Allow" in exc.headers else None
    if exc.status_code == 401:
        headers = {"WWW-Authenticate": "Bearer"}
    return error_response(request, exc.status_code, code, message, headers=headers)


async def database_error_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    if isinstance(exc, (OperationalError, InterfaceError, TimeoutError)) or (
        isinstance(exc, DBAPIError) and (
            exc.connection_invalidated or getattr(exc.orig, "sqlstate", None) == "42P01"
        )
    ):
        return error_response(request, 503, "database_unavailable", "Database unavailable; write outcome may be unknown. Do not automatically retry.")
    return error_response(request, 500, "internal_error", "Internal server error.")


async def account_error_handler(request: Request, exc: AccountRequired | AccountDisabled) -> JSONResponse:
    if isinstance(exc, AccountRequired):
        return error_response(request, 403, "account_required", "Account bootstrap required.")
    return error_response(request, 403, "permission_denied", "Permission denied.")
