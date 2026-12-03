"""Application-owned resource lifetime with blocking cleanup off the event loop."""
import logging
from contextlib import asynccontextmanager

import anyio
from fastapi import FastAPI

logger = logging.getLogger("travel_concierge_api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        resources = await anyio.to_thread.run_sync(
            app.state.dependencies.resource_factory, app.state.settings
        )
    except Exception:
        logger.error('{"event":"startup_failed"}')
        raise RuntimeError("Application resource startup failed.") from None
    app.state.resources = resources
    app.state.started = True
    try:
        yield
    finally:
        app.state.started = False
        app.state.resources = None
        try:
            with anyio.CancelScope(shield=True):
                await anyio.to_thread.run_sync(resources.close)
        except Exception:
            logger.error('{"event":"shutdown_failed"}')
            raise RuntimeError("Application resource shutdown failed.") from None
