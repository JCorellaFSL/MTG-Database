"""
Tests for health check and root endpoints.
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_root_endpoint(client: AsyncClient):
    """Test root endpoint returns correct information."""
    response = await client.get("/")
    assert response.status_code == 200
    
    data = response.json()
    assert data["message"] == "MTG Master Suite Backend API"
    assert data["version"] == "0.1.0"
    assert data["status"] == "healthy"
    assert "docs" in data


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    """Test health check endpoint."""
    response = await client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "healthy"
    assert data["database"] == "connected"
    assert "ai_service" in data
    assert data["version"] == "0.1.0"

