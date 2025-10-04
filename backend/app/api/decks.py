"""
Decks API endpoints for MTG Master Suite.

Provides REST API endpoints for deck management, building, and analysis.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, or_
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

from ..core.database import get_db
from ..models.deck import Deck, DeckCard
from ..models.card import Card
from ..services.deck_analyzer import DeckAnalyzer, analyze_deck
from ..utils.format_legality import FormatLegalityChecker

router = APIRouter()

# Pydantic models for request/response
class CreateDeckRequest(BaseModel):
    name: str
    description: Optional[str] = None
    format: Optional[str] = "Standard"
    is_public: bool = False

class AddCardToDeckRequest(BaseModel):
    card_id: str
    quantity: int = 1
    is_sideboard: bool = False

class UpdateDeckRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    format: Optional[str] = None
    is_public: Optional[bool] = None

@router.get("/")
async def get_decks(
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of decks to skip"),
    limit: int = Query(50, ge=1, le=100, description="Number of decks to return"),
    format: Optional[str] = Query(None, description="Filter by format"),
    search: Optional[str] = Query(None, description="Search deck names and descriptions"),
    public_only: bool = Query(False, description="Show only public decks")
):
    """
    Get decks with optional filtering and pagination.
    
    - **skip**: Number of decks to skip for pagination
    - **limit**: Maximum number of decks to return
    - **format**: Filter by deck format (e.g., 'Standard', 'Modern')
    - **search**: Search in deck name and description
    - **public_only**: Show only public decks
    """
    try:
        query = select(Deck).options(selectinload(Deck.cards))
        
        # Apply search filter
        if search:
            search_term = f"%{search.lower()}%"
            query = query.where(
                or_(
                    Deck.name.ilike(search_term),
                    Deck.description.ilike(search_term)
                )
            )
        
        # Apply format filter
        if format:
            query = query.where(Deck.format == format)
        
        # Apply public filter
        if public_only:
            query = query.where(Deck.is_public == True)
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        decks = result.scalars().all()
        
        return {
            "decks": [deck.to_dict() for deck in decks],
            "total": len(decks),
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving decks: {str(e)}")

@router.post("/")
async def create_deck(deck_data: CreateDeckRequest, db: AsyncSession = Depends(get_db)):
    """
    Create a new deck.
    """
    try:
        deck = Deck(
            name=deck_data.name,
            description=deck_data.description,
            format=deck_data.format,
            is_public=deck_data.is_public
        )
        
        db.add(deck)
        await db.commit()
        await db.refresh(deck)
        
        return deck.to_dict()
        
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating deck: {str(e)}")

@router.get("/{deck_id}")
async def get_deck(deck_id: str, db: AsyncSession = Depends(get_db)):
    """
    Get a specific deck by ID with all cards.
    
    - **deck_id**: The UUID of the deck
    """
    try:
        result = await db.execute(
            select(Deck)
            .options(selectinload(Deck.cards).selectinload(DeckCard.card))
            .where(Deck.id == deck_id)
        )
        deck = result.scalar_one_or_none()
        
        if not deck:
            raise HTTPException(status_code=404, detail="Deck not found")
        
        return deck.to_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving deck: {str(e)}")

@router.put("/{deck_id}")
async def update_deck(deck_id: str, deck_data: UpdateDeckRequest, db: AsyncSession = Depends(get_db)):
    """
    Update a deck's information.
    
    - **deck_id**: The UUID of the deck
    """
    try:
        result = await db.execute(select(Deck).where(Deck.id == deck_id))
        deck = result.scalar_one_or_none()
        
        if not deck:
            raise HTTPException(status_code=404, detail="Deck not found")
        
        # Update fields if provided
        if deck_data.name is not None:
            deck.name = deck_data.name
        if deck_data.description is not None:
            deck.description = deck_data.description
        if deck_data.format is not None:
            deck.format = deck_data.format
        if deck_data.is_public is not None:
            deck.is_public = deck_data.is_public
        
        await db.commit()
        await db.refresh(deck)
        
        return deck.to_dict()
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating deck: {str(e)}")

@router.delete("/{deck_id}")
async def delete_deck(deck_id: str, db: AsyncSession = Depends(get_db)):
    """
    Delete a deck and all its cards.
    
    - **deck_id**: The UUID of the deck
    """
    try:
        result = await db.execute(select(Deck).where(Deck.id == deck_id))
        deck = result.scalar_one_or_none()
        
        if not deck:
            raise HTTPException(status_code=404, detail="Deck not found")
        
        await db.delete(deck)
        await db.commit()
        
        return {"message": "Deck deleted successfully", "deck_id": deck_id}
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting deck: {str(e)}")

@router.post("/{deck_id}/cards")
async def add_card_to_deck(deck_id: str, card_data: AddCardToDeckRequest, db: AsyncSession = Depends(get_db)):
    """
    Add a card to a deck.
    
    - **deck_id**: The UUID of the deck
    """
    try:
        # Check if deck exists
        deck_result = await db.execute(select(Deck).where(Deck.id == deck_id))
        deck = deck_result.scalar_one_or_none()
        if not deck:
            raise HTTPException(status_code=404, detail="Deck not found")
        
        # Check if card exists
        card_result = await db.execute(select(Card).where(Card.id == card_data.card_id))
        card = card_result.scalar_one_or_none()
        if not card:
            raise HTTPException(status_code=404, detail="Card not found")
        
        # Check if card is already in deck
        existing_result = await db.execute(
            select(DeckCard).where(
                and_(
                    DeckCard.deck_id == deck_id,
                    DeckCard.card_id == card_data.card_id,
                    DeckCard.is_sideboard == card_data.is_sideboard
                )
            )
        )
        existing_card = existing_result.scalar_one_or_none()
        
        if existing_card:
            # Update quantity
            existing_card.quantity += card_data.quantity
        else:
            # Add new card
            deck_card = DeckCard(
                deck_id=deck_id,
                card_id=card_data.card_id,
                quantity=card_data.quantity,
                is_sideboard=card_data.is_sideboard
            )
            db.add(deck_card)
        
        await db.commit()
        
        return {"message": "Card added to deck successfully", "deck_id": deck_id, "card_id": card_data.card_id}
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error adding card to deck: {str(e)}")

@router.delete("/{deck_id}/cards/{card_id}")
async def remove_card_from_deck(
    deck_id: str, 
    card_id: str, 
    is_sideboard: bool = Query(False, description="Remove from sideboard"),
    quantity: Optional[int] = Query(None, description="Quantity to remove (all if not specified)"),
    db: AsyncSession = Depends(get_db)
):
    """
    Remove a card from a deck.
    
    - **deck_id**: The UUID of the deck
    - **card_id**: The Scryfall ID of the card
    - **is_sideboard**: Whether to remove from sideboard
    - **quantity**: Number of cards to remove (removes all if not specified)
    """
    try:
        result = await db.execute(
            select(DeckCard).where(
                and_(
                    DeckCard.deck_id == deck_id,
                    DeckCard.card_id == card_id,
                    DeckCard.is_sideboard == is_sideboard
                )
            )
        )
        deck_card = result.scalar_one_or_none()
        
        if not deck_card:
            raise HTTPException(status_code=404, detail="Card not found in deck")
        
        if quantity is None or quantity >= deck_card.quantity:
            # Remove all copies
            await db.delete(deck_card)
        else:
            # Remove specified quantity
            deck_card.quantity -= quantity
        
        await db.commit()
        
        return {"message": "Card removed from deck successfully", "deck_id": deck_id, "card_id": card_id}
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error removing card from deck: {str(e)}")

@router.get("/{deck_id}/stats")
async def get_deck_stats(deck_id: str, db: AsyncSession = Depends(get_db)):
    """
    Get statistics for a deck (mana curve, color distribution, etc.).
    
    - **deck_id**: The UUID of the deck
    """
    try:
        # Get deck with cards
        result = await db.execute(
            select(Deck)
            .options(selectinload(Deck.cards).selectinload(DeckCard.card))
            .where(Deck.id == deck_id)
        )
        deck = result.scalar_one_or_none()
        
        if not deck:
            raise HTTPException(status_code=404, detail="Deck not found")
        
        # Calculate stats
        total_cards = sum(dc.quantity for dc in deck.cards if not dc.is_sideboard)
        sideboard_cards = sum(dc.quantity for dc in deck.cards if dc.is_sideboard)
        
        # Mana curve
        mana_curve = {}
        for deck_card in deck.cards:
            if not deck_card.is_sideboard and deck_card.card:
                cmc = deck_card.card.cmc or 0
                mana_curve[cmc] = mana_curve.get(cmc, 0) + deck_card.quantity
        
        # Color distribution (simplified)
        colors = {"W": 0, "U": 0, "B": 0, "R": 0, "G": 0, "C": 0}
        for deck_card in deck.cards:
            if not deck_card.is_sideboard and deck_card.card:
                color_identity = deck_card.card.color_identity or ""
                for color in colors.keys():
                    if color in color_identity:
                        colors[color] += deck_card.quantity
        
        return {
            "deck_id": deck_id,
            "total_cards": total_cards,
            "sideboard_cards": sideboard_cards,
            "mana_curve": mana_curve,
            "color_distribution": colors,
            "format": deck.format
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating deck stats: {str(e)}")

@router.get("/{deck_id}/analysis")
async def get_comprehensive_analysis(deck_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get comprehensive deck analysis including mana curve, colors, types, and suggestions.
    
    - **deck_id**: The ID of the deck
    """
    try:
        analysis = await analyze_deck(deck_id, db)
        
        if not analysis:
            raise HTTPException(status_code=404, detail="Deck not found")
        
        return analysis
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing deck: {str(e)}")

@router.get("/{deck_id}/validate/{format_name}")
async def validate_deck_format(
    deck_id: int,
    format_name: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Validate deck against a specific format.
    
    - **deck_id**: The ID of the deck
    - **format_name**: Format to validate against (standard, modern, commander, etc.)
    """
    try:
        result = await db.execute(
            select(Deck)
            .options(selectinload(Deck.deck_cards).selectinload(DeckCard.card))
            .where(Deck.id == deck_id)
        )
        deck = result.scalar_one_or_none()
        
        if not deck:
            raise HTTPException(status_code=404, detail="Deck not found")
        
        analyzer = DeckAnalyzer(deck)
        validation_result = analyzer.validate_format(format_name)
        
        return {
            "deck_id": deck_id,
            "format": format_name,
            **validation_result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error validating deck: {str(e)}")

@router.get("/{deck_id}/mana-curve")
async def get_mana_curve(deck_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get detailed mana curve data for deck.
    
    - **deck_id**: The ID of the deck
    """
    try:
        result = await db.execute(
            select(Deck)
            .options(selectinload(Deck.deck_cards).selectinload(DeckCard.card))
            .where(Deck.id == deck_id)
        )
        deck = result.scalar_one_or_none()
        
        if not deck:
            raise HTTPException(status_code=404, detail="Deck not found")
        
        analyzer = DeckAnalyzer(deck)
        
        return {
            "deck_id": deck_id,
            "mana_curve": analyzer.get_mana_curve(),
            "average_cmc": analyzer.get_average_cmc()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating mana curve: {str(e)}")

@router.get("/{deck_id}/colors")
async def get_color_analysis(deck_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get detailed color distribution and mana base analysis.
    
    - **deck_id**: The ID of the deck
    """
    try:
        result = await db.execute(
            select(Deck)
            .options(selectinload(Deck.deck_cards).selectinload(DeckCard.card))
            .where(Deck.id == deck_id)
        )
        deck = result.scalar_one_or_none()
        
        if not deck:
            raise HTTPException(status_code=404, detail="Deck not found")
        
        analyzer = DeckAnalyzer(deck)
        
        return {
            "deck_id": deck_id,
            "color_distribution": analyzer.get_color_distribution(),
            "land_analysis": analyzer.get_land_analysis(),
            "mana_base_suggestions": analyzer.get_mana_base_suggestions()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing colors: {str(e)}")
