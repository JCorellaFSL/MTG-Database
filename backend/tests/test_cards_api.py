"""
Tests for card API endpoints.
"""

import pytest
from httpx import AsyncClient
from app.models.card import Card


@pytest.mark.asyncio
async def test_get_cards_empty(client: AsyncClient):
    """Test getting cards from empty database."""
    response = await client.get("/api/cards/")
    assert response.status_code == 200
    
    data = response.json()
    assert "cards" in data
    assert len(data["cards"]) == 0


@pytest.mark.asyncio
async def test_get_cards_with_data(client: AsyncClient, test_card: Card):
    """Test getting cards with data in database."""
    response = await client.get("/api/cards/")
    assert response.status_code == 200
    
    data = response.json()
    assert len(data["cards"]) == 1
    assert data["cards"][0]["name"] == "Lightning Bolt"


@pytest.mark.asyncio
async def test_get_card_by_id(client: AsyncClient, test_card: Card):
    """Test retrieving a specific card by ID."""
    response = await client.get(f"/api/cards/{test_card.id}")
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == test_card.id
    assert data["name"] == test_card.name


@pytest.mark.asyncio
async def test_get_nonexistent_card(client: AsyncClient):
    """Test retrieving a non-existent card."""
    response = await client.get("/api/cards/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_search_cards_by_name(client: AsyncClient, test_card: Card):
    """Test searching cards by name."""
    response = await client.get("/api/cards/search/Lightning")
    assert response.status_code == 200
    
    data = response.json()
    assert data["results"] >= 1
    assert data["cards"][0]["name"] == "Lightning Bolt"


@pytest.mark.asyncio
async def test_search_cards_exact_match(client: AsyncClient, test_card: Card):
    """Test exact name search."""
    response = await client.get("/api/cards/search/Lightning Bolt?exact=true")
    assert response.status_code == 200
    
    data = response.json()
    assert data["exact"] is True
    assert len(data["cards"]) >= 1


@pytest.mark.asyncio
async def test_filter_by_cmc(client: AsyncClient, test_card: Card):
    """Test filtering cards by converted mana cost."""
    response = await client.get("/api/cards/?mana_cost=1")
    assert response.status_code == 200
    
    data = response.json()
    assert len(data["cards"]) >= 1
    for card in data["cards"]:
        assert card["cmc"] == 1.0


@pytest.mark.asyncio
async def test_filter_by_type(client: AsyncClient, test_card: Card):
    """Test filtering cards by type."""
    response = await client.get("/api/cards/?card_type=Instant")
    assert response.status_code == 200
    
    data = response.json()
    assert len(data["cards"]) >= 1
    for card in data["cards"]:
        assert "Instant" in card["type_line"]


@pytest.mark.asyncio
async def test_database_stats(client: AsyncClient, test_card: Card):
    """Test getting database statistics."""
    response = await client.get("/api/cards/database/stats")
    assert response.status_code == 200
    
    data = response.json()
    assert "total_cards" in data
    assert "database_populated" in data
    assert data["total_cards"] >= 1

