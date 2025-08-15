"""
Cards API endpoints for MTG Master Suite.

Provides REST API endpoints for card search, retrieval, and management.
Enhanced with Scryfall API integration for comprehensive card data.
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_, func
from pydantic import BaseModel

from ..core.database import get_db
from ..models.card import Card
from ..models.collection import Collection, CollectionCard
from ..services.scryfall_client import get_scryfall_client, ScryfallError, ScryfallNotFoundError
from ..services.bulk_import import get_bulk_import_service, BulkImportError

router = APIRouter()

@router.get("/")
async def get_cards(
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of cards to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of cards to return"),
    search: Optional[str] = Query(None, description="Search term for card name or text"),
    colors: Optional[str] = Query(None, description="Filter by colors (e.g., 'WU' for white/blue)"),
    mana_cost: Optional[int] = Query(None, description="Filter by converted mana cost"),
    card_type: Optional[str] = Query(None, description="Filter by card type"),
):
    """
    Get cards with optional filtering and pagination.
    
    - **skip**: Number of cards to skip for pagination
    - **limit**: Maximum number of cards to return
    - **search**: Search in card name and oracle text
    - **colors**: Filter by color identity (e.g., 'WU', 'R', 'WUBRG')
    - **mana_cost**: Filter by converted mana cost
    - **card_type**: Filter by card type (e.g., 'Creature', 'Instant')
    """
    try:
        query = select(Card)
        
        # Apply search filter
        if search:
            search_term = f"%{search.lower()}%"
            query = query.where(
                or_(
                    Card.name.ilike(search_term),
                    Card.oracle_text.ilike(search_term),
                    Card.type_line.ilike(search_term)
                )
            )
        
        # Apply color filter
        if colors:
            # For now, simple color identity matching
            query = query.where(Card.color_identity.like(f"%{colors}%"))
        
        # Apply mana cost filter
        if mana_cost is not None:
            query = query.where(Card.cmc == mana_cost)
        
        # Apply card type filter
        if card_type:
            query = query.where(Card.type_line.ilike(f"%{card_type}%"))
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        cards = result.scalars().all()
        
        return {
            "cards": [card.to_dict() for card in cards],
            "total": len(cards),
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving cards: {str(e)}")

@router.get("/{card_id}")
async def get_card(card_id: str, db: AsyncSession = Depends(get_db)):
    """
    Get a specific card by ID.
    
    - **card_id**: The Scryfall ID of the card
    """
    try:
        result = await db.execute(select(Card).where(Card.id == card_id))
        card = result.scalar_one_or_none()
        
        if not card:
            raise HTTPException(status_code=404, detail="Card not found")
        
        return card.to_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving card: {str(e)}")

@router.get("/search/{name}")
async def search_cards_by_name(
    name: str,
    db: AsyncSession = Depends(get_db),
    exact: bool = Query(False, description="Exact name match"),
    limit: int = Query(20, ge=1, le=100, description="Number of results to return")
):
    """
    Search for cards by name.
    
    - **name**: Card name to search for
    - **exact**: Whether to search for exact matches only
    - **limit**: Maximum number of results to return
    """
    try:
        if exact:
            query = select(Card).where(Card.name.ilike(name))
        else:
            search_term = f"%{name.lower()}%"
            query = select(Card).where(Card.name.ilike(search_term))
        
        query = query.limit(limit)
        result = await db.execute(query)
        cards = result.scalars().all()
        
        return {
            "cards": [card.to_dict() for card in cards],
            "query": name,
            "exact": exact,
            "results": len(cards)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching cards: {str(e)}")

@router.get("/random/{count}")
async def get_random_cards(
    count: int = 1,
    db: AsyncSession = Depends(get_db)
):
    """
    Get random cards from the database.
    
    - **count**: Number of random cards to return (1-50)
    """
    if count < 1 or count > 50:
        raise HTTPException(status_code=400, detail="Count must be between 1 and 50")
    
    try:
        # SQLite doesn't have a built-in RANDOM() function in the same way,
        # so we'll use a simple approach for now
        query = select(Card).order_by(Card.id).limit(count * 10)  # Get more and sample
        result = await db.execute(query)
        all_cards = result.scalars().all()
        
        if not all_cards:
            return {"cards": [], "count": 0}
        
        # Simple random sampling
        import random
        random_cards = random.sample(all_cards, min(count, len(all_cards)))
        
        return {
            "cards": [card.to_dict() for card in random_cards],
            "count": len(random_cards)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting random cards: {str(e)}")

# Pydantic models for enhanced endpoints
class BulkImportRequest(BaseModel):
    bulk_type: str = "default_cards"
    update_existing: bool = True
    batch_size: int = 1000

class ScryfallSearchRequest(BaseModel):
    query: str
    unique: str = "cards"
    order: str = "name"
    dir: str = "auto"
    page: int = 1

# Enhanced endpoints with Scryfall integration

@router.get("/scryfall/search")
async def scryfall_search(
    query: str = Query(..., description="Scryfall search query"),
    unique: str = Query("cards", description="Uniqueness strategy"),
    order: str = Query("name", description="Sort order"),
    dir: str = Query("auto", description="Sort direction"),
    page: int = Query(1, ge=1, description="Page number")
):
    """
    Search cards using Scryfall API directly.
    
    This endpoint searches Scryfall's database directly and returns results
    without storing them in the local database. Useful for exploring cards
    before bulk import.
    
    - **query**: Scryfall search syntax (e.g., "c:blue cmc:3", "Lightning")
    - **unique**: How to handle duplicate cards
    - **order**: Field to sort results by
    - **dir**: Sort direction (auto, asc, desc)
    - **page**: Page number for pagination
    """
    try:
        async with await get_scryfall_client() as client:
            result = await client.search_cards(
                query=query,
                unique=unique,
                order=order,
                dir=dir,
                page=page
            )
            return result
    except ScryfallNotFoundError:
        return {
            "object": "list",
            "total_cards": 0,
            "has_more": False,
            "data": [],
            "message": "No cards found matching the query"
        }
    except ScryfallError as e:
        raise HTTPException(status_code=400, detail=f"Scryfall API error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@router.get("/scryfall/card/{card_id}")
async def get_scryfall_card(card_id: str):
    """
    Get a specific card from Scryfall API by ID.
    
    - **card_id**: Scryfall UUID of the card
    """
    try:
        async with await get_scryfall_client() as client:
            card = await client.get_card_by_id(card_id)
            return card
    except ScryfallNotFoundError:
        raise HTTPException(status_code=404, detail="Card not found")
    except ScryfallError as e:
        raise HTTPException(status_code=400, detail=f"Scryfall API error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving card: {str(e)}")

@router.get("/scryfall/named")
async def get_scryfall_card_by_name(
    exact: Optional[str] = Query(None, description="Exact card name"),
    fuzzy: Optional[str] = Query(None, description="Fuzzy card name"),
    set: Optional[str] = Query(None, description="Set code")
):
    """
    Get a card from Scryfall API by name.
    
    - **exact**: Exact card name match
    - **fuzzy**: Fuzzy card name match
    - **set**: Optional set code for specific printing
    """
    if not exact and not fuzzy:
        raise HTTPException(status_code=400, detail="Either 'exact' or 'fuzzy' parameter is required")
    
    if exact and fuzzy:
        raise HTTPException(status_code=400, detail="Cannot use both 'exact' and 'fuzzy' parameters")
    
    try:
        async with await get_scryfall_client() as client:
            name = exact if exact else fuzzy
            card = await client.get_card_by_name(name, set_code=set, exact=bool(exact))
            return card
    except ScryfallNotFoundError:
        raise HTTPException(status_code=404, detail="Card not found")
    except ScryfallError as e:
        raise HTTPException(status_code=400, detail=f"Scryfall API error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving card: {str(e)}")

@router.get("/scryfall/random")
async def get_scryfall_random_card(query: Optional[str] = Query(None, description="Filter query for random card")):
    """
    Get a random card from Scryfall API.
    
    - **query**: Optional search query to filter random results
    """
    try:
        async with await get_scryfall_client() as client:
            card = await client.get_random_card(query)
            return card
    except ScryfallError as e:
        raise HTTPException(status_code=400, detail=f"Scryfall API error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting random card: {str(e)}")

@router.get("/scryfall/autocomplete")
async def scryfall_autocomplete(
    q: str = Query(..., description="Partial card name"),
    include_extras: bool = Query(False, description="Include extra cards")
):
    """
    Get autocomplete suggestions from Scryfall API.
    
    - **q**: Partial card name to autocomplete
    - **include_extras**: Include extra/special cards in suggestions
    """
    try:
        async with await get_scryfall_client() as client:
            suggestions = await client.autocomplete_card_name(q, include_extras)
            return suggestions
    except ScryfallError as e:
        raise HTTPException(status_code=400, detail=f"Scryfall API error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting autocomplete: {str(e)}")

# Database management endpoints

@router.get("/database/stats")
async def get_database_stats(db: AsyncSession = Depends(get_db)):
    """
    Get statistics about the local card database.
    """
    try:
        # Count total cards
        total_result = await db.execute(select(func.count(Card.id)))
        total_cards = total_result.scalar()
        
        # Count by rarity
        rarity_result = await db.execute(
            select(Card.rarity, func.count(Card.id))
            .group_by(Card.rarity)
        )
        rarity_counts = dict(rarity_result.all())
        
        # Count by set
        set_result = await db.execute(
            select(Card.set_code, func.count(Card.id))
            .group_by(Card.set_code)
            .order_by(func.count(Card.id).desc())
            .limit(10)
        )
        top_sets = dict(set_result.all())
        
        # Count by color identity
        color_result = await db.execute(
            select(Card.color_identity, func.count(Card.id))
            .group_by(Card.color_identity)
            .order_by(func.count(Card.id).desc())
            .limit(10)
        )
        color_counts = {str(colors): count for colors, count in color_result.all()}
        
        return {
            "total_cards": total_cards,
            "rarity_distribution": rarity_counts,
            "top_sets": top_sets,
            "color_distribution": color_counts,
            "database_populated": total_cards > 0
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting database stats: {str(e)}")

@router.post("/database/bulk-import")
async def start_bulk_import(
    request: BulkImportRequest,
    background_tasks: BackgroundTasks
):
    """
    Start bulk import of cards from Scryfall.
    
    This is a background task that will download and import card data.
    Use the /database/import-status endpoint to check progress.
    
    - **bulk_type**: Type of bulk data to import (default_cards, oracle_cards, etc.)
    - **update_existing**: Whether to update existing cards
    - **batch_size**: Number of cards to process in each batch
    """
    try:
        import_service = get_bulk_import_service()
        
        # Start import in background
        background_tasks.add_task(
            import_service.full_import,
            bulk_type=request.bulk_type,
            update_existing=request.update_existing,
            batch_size=request.batch_size
        )
        
        return {
            "message": "Bulk import started",
            "bulk_type": request.bulk_type,
            "status": "started"
        }
        
    except BulkImportError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error starting bulk import: {str(e)}")

@router.get("/database/import-status")
async def get_import_status():
    """
    Get the current status of bulk import operations.
    """
    try:
        import_service = get_bulk_import_service()
        return import_service.progress.to_dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting import status: {str(e)}")

@router.get("/database/bulk-data-info")
async def get_bulk_data_info():
    """
    Get information about available Scryfall bulk data downloads.
    """
    try:
        import_service = get_bulk_import_service()
        bulk_data = await import_service.get_bulk_data_info()
        return bulk_data
    except BulkImportError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting bulk data info: {str(e)}")
