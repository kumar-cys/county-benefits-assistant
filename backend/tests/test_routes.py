"""Tests for the API routes — tests endpoints for answering, version management, and authentication."""

import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, AsyncMock, MagicMock
from app.main import app
from app.auth import get_password_hash


@pytest.fixture
def mock_admin_user():
    # Setup mock for user retrieval
    user = MagicMock()
    user.username = "admin"
    user.hashed_password = get_password_hash("password")
    return user


@pytest.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


class TestAskRoute:
    @pytest.mark.asyncio
    async def test_ask_no_active_policy(self, async_client):
        with patch("app.routers.chat.db_get_active_version", new_callable=AsyncMock) as mock_get_active:
            mock_get_active.return_value = None

            response = await async_client.post(
                "/api/v1/chat/ask",
                json={"question": "What is the income limit?", "session_id": "123"}
            )
            assert response.status_code == 503
            assert "No active policy version found" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_ask_success(self, async_client):
        with patch("app.routers.chat.db_get_active_version", new_callable=AsyncMock) as mock_get_active, \
             patch("app.routers.chat.run_rag_pipeline", new_callable=AsyncMock) as mock_rag, \
             patch("app.routers.chat.db_get_conversation", new_callable=AsyncMock) as mock_get_conv, \
             patch("app.routers.chat.db_add_message", new_callable=AsyncMock) as mock_add_msg:
            
            mock_active = MagicMock()
            mock_active.id = 1
            mock_get_active.return_value = mock_active
            
            mock_rag_result = MagicMock()
            mock_rag_result.answer = "The limit is $2,500."
            mock_rag_result.is_unknown = False
            mock_rag_result.citations = []
            mock_rag_result.latency_ms = 1500
            mock_rag_result.contact_referral = None
            mock_rag.return_value = mock_rag_result

            mock_get_conv.return_value = []
            
            response = await async_client.post(
                "/api/v1/chat/ask",
                json={"question": "What is the income limit?", "session_id": "123"}
            )
            assert response.status_code == 200
            data = response.json()
            assert data["answer"] == "The limit is $2,500."
            assert data["is_unknown"] is False
            assert "citations" in data


class TestAuthRoutes:
    @pytest.mark.asyncio
    async def test_login_success(self, async_client, mock_admin_user):
        with patch("app.auth.db_get_user", new_callable=AsyncMock) as mock_get_user:
            mock_get_user.return_value = mock_admin_user
            
            response = await async_client.post(
                "/api/v1/admin/token",
                data={"username": "admin", "password": "password"},
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            assert response.status_code == 200
            assert "access_token" in response.json()

    @pytest.mark.asyncio
    async def test_login_failure(self, async_client, mock_admin_user):
        with patch("app.auth.db_get_user", new_callable=AsyncMock) as mock_get_user:
            mock_get_user.return_value = mock_admin_user
            
            response = await async_client.post(
                "/api/v1/admin/token",
                data={"username": "admin", "password": "wrongpassword"},
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            assert response.status_code == 401


class TestVersionRoutes:
    @pytest.mark.asyncio
    async def test_get_versions_unauthorized(self, async_client):
        response = await async_client.get("/api/v1/admin/versions")
        assert response.status_code == 401
