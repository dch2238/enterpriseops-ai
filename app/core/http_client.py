import httpx

from app.core.config import settings


def create_http_client() -> httpx.AsyncClient:
    """Create a single pooled AsyncClient shared across the app lifecycle.

    Why: Opening a new AsyncClient per request triggers a fresh TCP + TLS
    handshake every time (~50-200ms overhead) and risks exhausting OS sockets
    under concurrent load.
    """
    # Explicit timeouts prevent hung LLM APIs/services from holding workers forever.
    # - timeout: max seconds to wait for reading/writing/pool acquisition
    # - connect: fail fast (5s) if the remote host isn't even accepting connections
    timeout = httpx.Timeout(
        timeout=settings.request_timeout_seconds,
        connect=5.0,
    )

    # Connection pool caps prevent unbounded memory/file-descriptor growth.
    # - max_connections: hard ceiling on simultaneous open connections
    # - max_keepalive_connections: idle connections kept warm for fast reuse

    limits = httpx.Limits(
        max_connections=100,
        max_keepalive_connections=20,
    )
    return httpx.AsyncClient(timeout=timeout, limits=limits)

