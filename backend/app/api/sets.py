"""
MTG Sets API endpoints for MTG Master Suite.

Provides REST API endpoints for set information and browsing.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from datetime import datetime

from ..core.database import get_db
from ..models.mtg_set import MTGSet
from ..services.scryfall_client import get_scryfall_client, ScryfallError

router = APIRouter()


@router.get("/")
async def get_sets(
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of sets to skip"),
    limit: int = Query(100, ge=1, le=500, description="Number of sets to return"),
    set_type: Optional[str] = Query(None, description="Filter by set type"),
    search: Optional[str] = Query(None, description="Search set names and codes"),
    released_only: bool = Query(False, description="Show only released sets")
):
    """
    Get MTG sets with optional filtering and pagination.
    
    - **skip**: Number of sets to skip for pagination
    - **limit**: Maximum number of sets to return
    - **set_type**: Filter by set type (core, expansion, masters, etc.)
    - **search**: Search in set name and code
    - **released_only**: Show only sets that have been released
    """
    try:
        query = select(MTGSet)
        
        # Apply search filter
        if search:
            search_term = f"%{search.lower()}%"
            query = query.where(
                or_(
                    MTGSet.name.ilike(search_term),
                    MTGSet.code.ilike(search_term)
                )
            )
        
        # Apply set type filter
        if set_type:
            query = query.where(MTGSet.set_type == set_type)
        
        # Apply released filter
        if released_only:
            query = query.where(MTGSet.released_at <= datetime.utcnow())
        
        # Order by release date (newest first)
        query = query.order_by(MTGSet.released_at.desc())
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        sets = result.scalars().all()
        
        return {
            "sets": [mtg_set.to_dict() for mtg_set in sets],
            "total": len(sets),
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving sets: {str(e)}")


@router.get("/{set_code}")
async def get_set(set_code: str, db: AsyncSession = Depends(get_db)):
    """
    Get a specific set by code.
    
    - **set_code**: The set code (e.g., "DOM" for Dominaria)
    """
    try:
        result = await db.execute(select(MTGSet).where(MTGSet.code == set_code.upper()))
        mtg_set = result.scalar_one_or_none()
        
        if not mtg_set:
            raise HTTPException(status_code=404, detail="Set not found")
        
        return mtg_set.to_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving set: {str(e)}")


@router.get("/scryfall/all")
async def get_scryfall_sets():
    """
    Get all sets from Scryfall API.
    
    This returns the latest set information directly from Scryfall
    without storing it in the local database.
    """
    try:
        async with await get_scryfall_client() as client:
            sets_data = await client.get_sets()
            return sets_data
    except ScryfallError as e:
        raise HTTPException(status_code=400, detail=f"Scryfall API error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting sets: {str(e)}")


@router.get("/scryfall/{set_code}")
async def get_scryfall_set(set_code: str):
    """
    Get a specific set from Scryfall API by code.
    
    - **set_code**: The set code (e.g., "DOM")
    """
    try:
        async with await get_scryfall_client() as client:
            set_data = await client.get_set_by_code(set_code)
            return set_data
    except ScryfallError as e:
        raise HTTPException(status_code=400, detail=f"Scryfall API error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting set: {str(e)}")


@router.get("/types/list")
async def get_set_types(db: AsyncSession = Depends(get_db)):
    """
    Get list of all set types in the database.
    """
    try:
        result = await db.execute(
            select(MTGSet.set_type, func.count(MTGSet.id))
            .group_by(MTGSet.set_type)
            .order_by(func.count(MTGSet.id).desc())
        )
        set_types = result.all()
        
        return {
            "set_types": [
                {"type": set_type, "count": count}
                for set_type, count in set_types
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting set types: {str(e)}")


@router.get("/stats/summary")
async def get_set_stats(db: AsyncSession = Depends(get_db)):
    """
    Get overall set statistics.
    """
    try:
        # Count total sets
        total_result = await db.execute(select(func.count(MTGSet.id)))
        total_sets = total_result.scalar()
        
        # Count released sets
        released_result = await db.execute(
            select(func.count(MTGSet.id))
            .where(MTGSet.released_at <= datetime.utcnow())
        )
        released_sets = released_result.scalar()
        
        # Get most recent set
        recent_result = await db.execute(
            select(MTGSet)
            .where(MTGSet.released_at <= datetime.utcnow())
            .order_by(MTGSet.released_at.desc())
            .limit(1)
        )
        most_recent = recent_result.scalar_one_or_none()
        
        return {
            "total_sets": total_sets,
            "released_sets": released_sets,
            "unreleased_sets": total_sets - released_sets,
            "most_recent_set": most_recent.to_dict() if most_recent else None
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting set stats: {str(e)}")

