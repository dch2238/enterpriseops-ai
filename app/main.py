import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import uuid4

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.http_client import create_http_client


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Startup: create ONE shared HTTP client and attach it to app.state.
    app.state.http_client = create_http_client()
    try:
        # Everything before yield runs on startup; app serves requests during yield.
        yield
    finally:
        # Shutdown: always close the pool so no open sockets leak on restart/crash.
        await app.state.http_client.aclose()


app = FastAPI(title=settings.app_name, lifespan=lifespan)


# Global handler for upstream timeouts -> 504 Gateway Timeout.
# Why: Never leak raw stack traces or provider internals to API callers.
@app.exception_handler(httpx.TimeoutException)
async def handle_upstream_timeout(
    request: Request, exc: httpx.TimeoutException
) -> JSONResponse:
    return JSONResponse(
        status_code=504,
        content={
            "error_code": "UPSTREAM_TIMEOUT",
            "message": "An upstream service did not respond in time.",
            "request_id": str(uuid4()),
        },
    )


# Global handler for other upstream failures -> 502 Bad Gateway.
@app.exception_handler(httpx.RequestError)
async def handle_upstream_error(
    request: Request, exc: httpx.RequestError
) -> JSONResponse:
    return JSONResponse(
        status_code=502,
        content={
            "error_code": "UPSTREAM_ERROR",
            "message": "Failed to reach an upstream service.",
            "request_id": str(uuid4()),
        },
    )


# Liveness probe: "Is the process running?" If this fails, restart the container.
@app.get("/health")
async def health() -> dict[str, str]:
    return {
        "status": "ok",
        "env": settings.app_env,
        "python": f"{sys.version_info.major}.{sys.version_info.minor}",
    }


# Readiness probe: "Are dependencies ready for traffic?"
# Later we'll also check Postgres and Redis here.
@app.get("/health/ready")
async def health_ready(request: Request) -> JSONResponse:
    client: httpx.AsyncClient | None = getattr(request.app.state, "http_client", None)
    if client is None or client.is_closed:
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "reason": "http_client_unavailable"},
        )
    return JSONResponse(status_code=200, content={"status": "ready"})