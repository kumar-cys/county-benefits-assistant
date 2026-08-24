import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "County Benefits AI Assistant"}

@pytest.mark.asyncio
async def test_upload_policy_no_auth():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/policy/upload", data={"version_label": "v1"})
    assert response.status_code == 403

@pytest.mark.asyncio
async def test_ask_question_empty():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/ask", json={"question": "", "session_id": "123"})
    assert response.status_code == 422
