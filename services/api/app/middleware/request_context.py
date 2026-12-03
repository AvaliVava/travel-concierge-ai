"""ASGI boundary: generated IDs, safe errors and logs without request values."""
import json
import logging
from time import perf_counter
from uuid import uuid4

from starlette.requests import Request
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from travel_concierge_api.middleware.errors import error_response

logger = logging.getLogger("travel_concierge_api")


class RequestContextMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        state = scope.setdefault("state", {})
        state["request_id"] = str(uuid4())
        state["error_category"] = None
        started = False
        status = 500
        began = perf_counter()

        async def send_with_id(message: Message) -> None:
            nonlocal started, status
            if message["type"] == "http.response.start":
                started, status = True, message["status"]
                headers = [(k, v) for k, v in message.get("headers", []) if k.lower() != b"x-request-id"]
                message = {
                    **message,
                    "headers": [*headers, (b"x-request-id", state["request_id"].encode("ascii"))],
                }
            await send(message)

        try:
            await self.app(scope, receive, send_with_id)
        except Exception:
            state["error_category"] = "internal_error"
            if started:
                # Preserve protocol failure without logging the original exception.
                raise RuntimeError("Response delivery failed.") from None
            response = error_response(Request(scope), 500, "internal_error", "Internal server error.")
            await response(scope, receive, send_with_id)
        finally:
            route = scope.get("route")
            method = scope.get("method", "OTHER")
            logger.info(json.dumps({
                "request_id": state["request_id"],
                "route": getattr(route, "path", "unmatched"),
                "method": method if method in {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"} else "OTHER",
                "status": status,
                "duration_ms": round((perf_counter() - began) * 1000, 3),
                "error_category": state["error_category"],
            }))
