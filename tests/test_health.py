import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app, lifespan


@pytest.mark.asyncio
async def test_health() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["python"] == "3.12"


@pytest.mark.asyncio
async def test_health_ready_with_lifespan() -> None:
    # Entering lifespan explicitly simulates FastAPI startup and shutdown.
    # ASGITransport alone does NOT run lifespan events.
    async with lifespan(app):
        assert not app.state.http_client.is_closed
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/health/ready")

        assert response.status_code == 200
        assert response.json() == {"status": "ready"}

    # After exiting lifespan, verify shutdown closed the pool cleanly.
    assert app.state.http_client.is_closed