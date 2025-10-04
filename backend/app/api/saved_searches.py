"""
Saved Searches API endpoints for MTG Master Suite.

Provides endpoints for managing saved search queries.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from pydantic import BaseModel
from datetime import datetime

from ..core.database import get_db
from ..models.saved_search import SavedSearch

router = APIRouter()


# Pydantic models
class CreateSavedSearchRequest(BaseModel):
    name: str
    description: Optional[str] = None
    query: Optional[str] = None
    filters: Optional[dict] = None
    is_favorite: bool = False
    user_id: Optional[int] = None


class UpdateSavedSearchRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    query: Optional[str] = None
    filters: Optional[dict] = None
    is_favorite: Optional[bool] = None


@router.get("/")
async def get_saved_searches(
    db: AsyncSession = Depends(get_db),
    user_id: Optional[int] = Query(None, description="Filter by user ID"),
    favorites_only: bool = Query(False, description="Show only favorites"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100)
):
    """
    Get saved searches with optional filtering.
    
    - **user_id**: Filter searches by user
    - **favorites_only**: Show only favorite searches
    - **skip**: Pagination offset
    - **limit**: Maximum results to return
    """
    try:
        query = select(SavedSearch)
        
        if user_id is not None:
            query = query.where(SavedSearch.user_id == user_id)
        
        if favorites_only:
            query = query.where(SavedSearch.is_favorite == True)
        
        # Order by favorites first, then most used
        query = query.order_by(
            SavedSearch.is_favorite.desc(),
            SavedSearch.times_used.desc(),
            SavedSearch.created_at.desc()
        )
        
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        searches = result.scalars().all()
        
        return {
            "saved_searches": [search.to_dict() for search in searches],
            "total": len(searches),
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving saved searches: {str(e)}")


@router.post("/")
async def create_saved_search(search_data: CreateSavedSearchRequest, db: AsyncSession = Depends(get_db)):
    """
    Create a new saved search.
    """
    try:
        search = SavedSearch(
            name=search_data.name,
            description=search_data.description,
            query=search_data.query,
            filters=search_data.filters,
            is_favorite=search_data.is_favorite,
            user_id=search_data.user_id
        )
        
        db.add(search)
        await db.commit()
        await db.refresh(search)
        
        return search.to_dict()
        
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating saved search: {str(e)}")


@router.get("/{search_id}")
async def get_saved_search(search_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get a specific saved search by ID.
    """
    try:
        result = await db.execute(select(SavedSearch).where(SavedSearch.id == search_id))
        search = result.scalar_one_or_none()
        
        if not search:
            raise HTTPException(status_code=404, detail="Saved search not found")
        
        return search.to_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving saved search: {str(e)}")


@router.put("/{search_id}")
async def update_saved_search(
    search_id: int,
    search_data: UpdateSavedSearchRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Update a saved search.
    """
    try:
        result = await db.execute(select(SavedSearch).where(SavedSearch.id == search_id))
        search = result.scalar_one_or_none()
        
        if not search:
            raise HTTPException(status_code=404, detail="Saved search not found")
        
        # Update fields if provided
        if search_data.name is not None:
            search.name = search_data.name
        if search_data.description is not None:
            search.description = search_data.description
        if search_data.query is not None:
            search.query = search_data.query
        if search_data.filters is not None:
            search.filters = search_data.filters
        if search_data.is_favorite is not None:
            search.is_favorite = search_data.is_favorite
        
        await db.commit()
        await db.refresh(search)
        
        return search.to_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating saved search: {str(e)}")


@router.post("/{search_id}/use")
async def record_search_use(search_id: int, db: AsyncSession = Depends(get_db)):
    """
    Record that a saved search was used.
    Increments usage counter and updates last used timestamp.
    """
    try:
        result = await db.execute(select(SavedSearch).where(SavedSearch.id == search_id))
        search = result.scalar_one_or_none()
        
        if not search:
            raise HTTPException(status_code=404, detail="Saved search not found")
        
        search.times_used += 1
        search.last_used_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(search)
        
        return search.to_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error recording search use: {str(e)}")


@router.delete("/{search_id}")
async def delete_saved_search(search_id: int, db: AsyncSession = Depends(get_db)):
    """
    Delete a saved search.
    """
    try:
        result = await db.execute(select(SavedSearch).where(SavedSearch.id == search_id))
        search = result.scalar_one_or_none()
        
        if not search:
            raise HTTPException(status_code=404, detail="Saved search not found")
        
        await db.delete(search)
        await db.commit()
        
        return {"message": "Saved search deleted successfully", "search_id": search_id}
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting saved search: {str(e)}")


@router.get("/stats/popular")
async def get_popular_searches(
    db: AsyncSession = Depends(get_db),
    limit: int = Query(10, ge=1, le=50)
):
    """
    Get most popular saved searches.
    """
    try:
        result = await db.execute(
            select(SavedSearch)
            .order_by(SavedSearch.times_used.desc())
            .limit(limit)
        )
        searches = result.scalars().all()
        
        return {
            "popular_searches": [search.to_dict() for search in searches]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving popular searches: {str(e)}")

