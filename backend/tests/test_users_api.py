"""
Tests for user API endpoints.
"""

import pytest
from httpx import AsyncClient
from app.models.user import User


@pytest.mark.asyncio
async def test_create_user(client: AsyncClient):
    """Test creating a new user."""
    user_data = {
        "username": "newuser",
        "email": "newuser@example.com",
        "display_name": "New User",
        "preferred_format": "modern"
    }
    
    response = await client.post("/api/users/", json=user_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["username"] == "newuser"
    assert data["email"] == "newuser@example.com"
    assert data["display_name"] == "New User"
    assert data["preferred_format"] == "modern"
    assert "id" in data


@pytest.mark.asyncio
async def test_create_duplicate_username(client: AsyncClient, test_user: User):
    """Test creating a user with duplicate username fails."""
    user_data = {
        "username": test_user.username,
        "email": "different@example.com"
    }
    
    response = await client.post("/api/users/", json=user_data)
    assert response.status_code == 400
    assert "Username already exists" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_user(client: AsyncClient, test_user: User):
    """Test retrieving a user by ID."""
    response = await client.get(f"/api/users/{test_user.id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == test_user.id
    assert data["username"] == test_user.username
    assert data["email"] == test_user.email


@pytest.mark.asyncio
async def test_get_nonexistent_user(client: AsyncClient):
    """Test retrieving a non-existent user."""
    response = await client.get("/api/users/99999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_users(client: AsyncClient, test_user: User):
    """Test listing all users."""
    response = await client.get("/api/users/")
    assert response.status_code == 200
    
    data = response.json()
    assert "users" in data
    assert len(data["users"]) >= 1
    assert data["users"][0]["id"] == test_user.id


@pytest.mark.asyncio
async def test_update_user(client: AsyncClient, test_user: User):
    """Test updating a user."""
    update_data = {
        "display_name": "Updated Name",
        "preferred_format": "commander"
    }
    
    response = await client.put(f"/api/users/{test_user.id}", json=update_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["display_name"] == "Updated Name"
    assert data["preferred_format"] == "commander"


@pytest.mark.asyncio
async def test_delete_user(client: AsyncClient, test_user: User):
    """Test deleting a user."""
    response = await client.delete(f"/api/users/{test_user.id}")
    assert response.status_code == 200
    
    # Verify user is deleted
    get_response = await client.get(f"/api/users/{test_user.id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_get_user_stats(client: AsyncClient, test_user: User):
    """Test getting user statistics."""
    response = await client.get("/api/users/stats/summary")
    assert response.status_code == 200
    
    data = response.json()
    assert "total_users" in data
    assert "active_users" in data
    assert data["total_users"] >= 1

