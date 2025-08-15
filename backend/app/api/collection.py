"""
Collection API endpoints for MTG Master Suite.

Provides REST API endpoints for collection management and card tracking.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, or_
from sqlalchemy.orm import selectinload
from pydantic import BaseModel
from enum import Enum

from ..core.database import get_db
from ..models.collection import Collection, CollectionCard
from ..models.card import Card

router = APIRouter()

# Enums for validation
class CardCondition(str, Enum):
    mint = "mint"
    near_mint = "near_mint"
    lightly_played = "lightly_played"
    moderately_played = "moderately_played"
    heavily_played = "heavily_played"
    damaged = "damaged"

class CardLanguage(str, Enum):
    en = "en"
    es = "es"
    fr = "fr"
    de = "de"
    it = "it"
    pt = "pt"
    ja = "ja"
    ko = "ko"
    ru = "ru"
    zhs = "zhs"
    zht = "zht"

# Pydantic models for request/response
class CreateCollectionRequest(BaseModel):
    name: str
    description: Optional[str] = None
    is_public: bool = False

class AddCardToCollectionRequest(BaseModel):
    card_id: str
    quantity: int = 1
    condition: CardCondition = CardCondition.near_mint
    language: CardLanguage = CardLanguage.en
    foil: bool = False
    price_paid: Optional[float] = None
    notes: Optional[str] = None

class UpdateCollectionCardRequest(BaseModel):
    quantity: Optional[int] = None
    condition: Optional[CardCondition] = None
    language: Optional[CardLanguage] = None
    foil: Optional[bool] = None
    price_paid: Optional[float] = None
    notes: Optional[str] = None

@router.get("/")
async def get_collections(
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of collections to skip"),
    limit: int = Query(50, ge=1, le=100, description="Number of collections to return"),
    search: Optional[str] = Query(None, description="Search collection names and descriptions"),
    public_only: bool = Query(False, description="Show only public collections")
):
    """
    Get collections with optional filtering and pagination.
    
    - **skip**: Number of collections to skip for pagination
    - **limit**: Maximum number of collections to return
    - **search**: Search in collection name and description
    - **public_only**: Show only public collections
    """
    try:
        query = select(Collection).options(selectinload(Collection.cards))
        
        # Apply search filter
        if search:
            search_term = f"%{search.lower()}%"
            query = query.where(
                or_(
                    Collection.name.ilike(search_term),
                    Collection.description.ilike(search_term)
                )
            )
        
        # Apply public filter
        if public_only:
            query = query.where(Collection.is_public == True)
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        collections = result.scalars().all()
        
        return {
            "collections": [collection.to_dict() for collection in collections],
            "total": len(collections),
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving collections: {str(e)}")

@router.post("/")
async def create_collection(collection_data: CreateCollectionRequest, db: AsyncSession = Depends(get_db)):
    """
    Create a new collection.
    """
    try:
        collection = Collection(
            name=collection_data.name,
            description=collection_data.description,
            is_public=collection_data.is_public
        )
        
        db.add(collection)
        await db.commit()
        await db.refresh(collection)
        
        return collection.to_dict()
        
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating collection: {str(e)}")

@router.get("/{collection_id}")
async def get_collection(collection_id: str, db: AsyncSession = Depends(get_db)):
    """
    Get a specific collection by ID with all cards.
    
    - **collection_id**: The UUID of the collection
    """
    try:
        result = await db.execute(
            select(Collection)
            .options(selectinload(Collection.cards).selectinload(CollectionCard.card))
            .where(Collection.id == collection_id)
        )
        collection = result.scalar_one_or_none()
        
        if not collection:
            raise HTTPException(status_code=404, detail="Collection not found")
        
        return collection.to_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving collection: {str(e)}")

@router.delete("/{collection_id}")
async def delete_collection(collection_id: str, db: AsyncSession = Depends(get_db)):
    """
    Delete a collection and all its cards.
    
    - **collection_id**: The UUID of the collection
    """
    try:
        result = await db.execute(select(Collection).where(Collection.id == collection_id))
        collection = result.scalar_one_or_none()
        
        if not collection:
            raise HTTPException(status_code=404, detail="Collection not found")
        
        await db.delete(collection)
        await db.commit()
        
        return {"message": "Collection deleted successfully", "collection_id": collection_id}
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting collection: {str(e)}")

@router.post("/{collection_id}/cards")
async def add_card_to_collection(
    collection_id: str, 
    card_data: AddCardToCollectionRequest, 
    db: AsyncSession = Depends(get_db)
):
    """
    Add a card to a collection.
    
    - **collection_id**: The UUID of the collection
    """
    try:
        # Check if collection exists
        collection_result = await db.execute(select(Collection).where(Collection.id == collection_id))
        collection = collection_result.scalar_one_or_none()
        if not collection:
            raise HTTPException(status_code=404, detail="Collection not found")
        
        # Check if card exists
        card_result = await db.execute(select(Card).where(Card.id == card_data.card_id))
        card = card_result.scalar_one_or_none()
        if not card:
            raise HTTPException(status_code=404, detail="Card not found")
        
        # Check if card is already in collection with same condition/language/foil
        existing_result = await db.execute(
            select(CollectionCard).where(
                and_(
                    CollectionCard.collection_id == collection_id,
                    CollectionCard.card_id == card_data.card_id,
                    CollectionCard.condition == card_data.condition.value,
                    CollectionCard.language == card_data.language.value,
                    CollectionCard.foil == card_data.foil
                )
            )
        )
        existing_card = existing_result.scalar_one_or_none()
        
        if existing_card:
            # Update quantity
            existing_card.quantity += card_data.quantity
            if card_data.price_paid:
                # Update average price (simple approach)
                total_value = (existing_card.price_paid or 0) * (existing_card.quantity - card_data.quantity)
                total_value += card_data.price_paid * card_data.quantity
                existing_card.price_paid = total_value / existing_card.quantity
            if card_data.notes:
                existing_card.notes = card_data.notes
        else:
            # Add new card
            collection_card = CollectionCard(
                collection_id=collection_id,
                card_id=card_data.card_id,
                quantity=card_data.quantity,
                condition=card_data.condition.value,
                language=card_data.language.value,
                foil=card_data.foil,
                price_paid=card_data.price_paid,
                notes=card_data.notes
            )
            db.add(collection_card)
        
        await db.commit()
        
        return {
            "message": "Card added to collection successfully", 
            "collection_id": collection_id, 
            "card_id": card_data.card_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error adding card to collection: {str(e)}")

@router.put("/{collection_id}/cards/{card_id}")
async def update_collection_card(
    collection_id: str,
    card_id: str,
    card_data: UpdateCollectionCardRequest,
    condition: CardCondition = Query(CardCondition.near_mint, description="Card condition"),
    language: CardLanguage = Query(CardLanguage.en, description="Card language"),
    foil: bool = Query(False, description="Is foil"),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a card in a collection.
    
    - **collection_id**: The UUID of the collection
    - **card_id**: The Scryfall ID of the card
    - **condition**: Card condition for identification
    - **language**: Card language for identification
    - **foil**: Foil status for identification
    """
    try:
        result = await db.execute(
            select(CollectionCard).where(
                and_(
                    CollectionCard.collection_id == collection_id,
                    CollectionCard.card_id == card_id,
                    CollectionCard.condition == condition.value,
                    CollectionCard.language == language.value,
                    CollectionCard.foil == foil
                )
            )
        )
        collection_card = result.scalar_one_or_none()
        
        if not collection_card:
            raise HTTPException(status_code=404, detail="Card not found in collection")
        
        # Update fields if provided
        if card_data.quantity is not None:
            collection_card.quantity = card_data.quantity
        if card_data.condition is not None:
            collection_card.condition = card_data.condition.value
        if card_data.language is not None:
            collection_card.language = card_data.language.value
        if card_data.foil is not None:
            collection_card.foil = card_data.foil
        if card_data.price_paid is not None:
            collection_card.price_paid = card_data.price_paid
        if card_data.notes is not None:
            collection_card.notes = card_data.notes
        
        await db.commit()
        
        return {
            "message": "Collection card updated successfully",
            "collection_id": collection_id,
            "card_id": card_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating collection card: {str(e)}")

@router.delete("/{collection_id}/cards/{card_id}")
async def remove_card_from_collection(
    collection_id: str,
    card_id: str,
    condition: CardCondition = Query(CardCondition.near_mint, description="Card condition"),
    language: CardLanguage = Query(CardLanguage.en, description="Card language"),
    foil: bool = Query(False, description="Is foil"),
    quantity: Optional[int] = Query(None, description="Quantity to remove (all if not specified)"),
    db: AsyncSession = Depends(get_db)
):
    """
    Remove a card from a collection.
    
    - **collection_id**: The UUID of the collection
    - **card_id**: The Scryfall ID of the card
    - **condition**: Card condition for identification
    - **language**: Card language for identification
    - **foil**: Foil status for identification
    - **quantity**: Number of cards to remove (removes all if not specified)
    """
    try:
        result = await db.execute(
            select(CollectionCard).where(
                and_(
                    CollectionCard.collection_id == collection_id,
                    CollectionCard.card_id == card_id,
                    CollectionCard.condition == condition.value,
                    CollectionCard.language == language.value,
                    CollectionCard.foil == foil
                )
            )
        )
        collection_card = result.scalar_one_or_none()
        
        if not collection_card:
            raise HTTPException(status_code=404, detail="Card not found in collection")
        
        if quantity is None or quantity >= collection_card.quantity:
            # Remove all copies
            await db.delete(collection_card)
        else:
            # Remove specified quantity
            collection_card.quantity -= quantity
        
        await db.commit()
        
        return {
            "message": "Card removed from collection successfully",
            "collection_id": collection_id,
            "card_id": card_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error removing card from collection: {str(e)}")

@router.get("/{collection_id}/stats")
async def get_collection_stats(collection_id: str, db: AsyncSession = Depends(get_db)):
    """
    Get statistics for a collection (total cards, value, etc.).
    
    - **collection_id**: The UUID of the collection
    """
    try:
        # Get collection with cards
        result = await db.execute(
            select(Collection)
            .options(selectinload(Collection.cards).selectinload(CollectionCard.card))
            .where(Collection.id == collection_id)
        )
        collection = result.scalar_one_or_none()
        
        if not collection:
            raise HTTPException(status_code=404, detail="Collection not found")
        
        # Calculate stats
        total_cards = sum(cc.quantity for cc in collection.cards)
        total_value = sum((cc.price_paid or 0) * cc.quantity for cc in collection.cards)
        
        # Condition distribution
        conditions = {}
        for collection_card in collection.cards:
            condition = collection_card.condition
            conditions[condition] = conditions.get(condition, 0) + collection_card.quantity
        
        # Color distribution
        colors = {"W": 0, "U": 0, "B": 0, "R": 0, "G": 0, "C": 0}
        for collection_card in collection.cards:
            if collection_card.card:
                color_identity = collection_card.card.color_identity or ""
                for color in colors.keys():
                    if color in color_identity:
                        colors[color] += collection_card.quantity
        
        # Rarity distribution
        rarities = {}
        for collection_card in collection.cards:
            if collection_card.card:
                rarity = collection_card.card.rarity or "common"
                rarities[rarity] = rarities.get(rarity, 0) + collection_card.quantity
        
        return {
            "collection_id": collection_id,
            "total_cards": total_cards,
            "total_value": round(total_value, 2),
            "condition_distribution": conditions,
            "color_distribution": colors,
            "rarity_distribution": rarities,
            "foil_count": sum(cc.quantity for cc in collection.cards if cc.foil),
            "unique_cards": len(collection.cards)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating collection stats: {str(e)}")
