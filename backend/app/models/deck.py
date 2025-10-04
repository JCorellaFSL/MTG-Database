"""
Deck models for MTG Master Suite.

Represents decks and their card relationships with quantities
and categories (main deck, sideboard).
"""

from typing import List, Dict, Any, Optional
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base

class Deck(Base):
    """
    Magic: The Gathering deck model.
    
    Represents a complete deck with metadata, format information,
    and relationships to cards.
    """
    __tablename__ = "decks"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    description = Column(Text)
    
    # Deck metadata
    format = Column(String, index=True)  # "standard", "modern", "commander", etc.
    archetype = Column(String)  # "aggro", "control", "combo", "midrange"
    colors = Column(String)  # "WUB" for color identity
    
    # Status and visibility
    is_public = Column(Boolean, default=False)
    is_legal = Column(Boolean, default=True)
    validation_errors = Column(Text)  # JSON string of validation issues
    
    # Statistics (cached for performance)
    total_cards = Column(Integer, default=0)
    main_deck_size = Column(Integer, default=0)
    sideboard_size = Column(Integer, default=0)
    average_cmc = Column(Integer, default=0)
    
    # Ownership and timestamps
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Nullable for now, will require auth later
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="decks")
    deck_cards = relationship("DeckCard", back_populates="deck", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Deck(name='{self.name}', format='{self.format}')>"
    
    @property
    def main_deck_cards(self) -> List['DeckCard']:
        """Get main deck cards only."""
        return [dc for dc in self.deck_cards if not dc.is_sideboard]
    
    @property
    def sideboard_cards(self) -> List['DeckCard']:
        """Get sideboard cards only."""
        return [dc for dc in self.deck_cards if dc.is_sideboard]
    
    def get_card_quantity(self, card_id: str, is_sideboard: bool = False) -> int:
        """Get quantity of a specific card in the deck."""
        for deck_card in self.deck_cards:
            if deck_card.card_id == card_id and deck_card.is_sideboard == is_sideboard:
                return deck_card.quantity
        return 0
    
    def calculate_statistics(self) -> Dict[str, Any]:
        """Calculate deck statistics."""
        main_cards = self.main_deck_cards
        
        if not main_cards:
            return {
                "total_cards": 0,
                "average_cmc": 0,
                "color_distribution": {},
                "type_distribution": {},
                "mana_curve": {},
            }
        
        total_cards = sum(dc.quantity for dc in main_cards)
        total_cmc = sum(dc.card.cmc * dc.quantity for dc in main_cards if dc.card.cmc)
        average_cmc = total_cmc / total_cards if total_cards > 0 else 0
        
        # Color distribution
        color_counts = {}
        for dc in main_cards:
            if dc.card.colors:
                for color in dc.card.colors:
                    color_counts[color] = color_counts.get(color, 0) + dc.quantity
        
        # Type distribution
        type_counts = {}
        for dc in main_cards:
            if dc.card.type_line:
                card_types = dc.card.type_line.split(" — ")[0].split()
                for card_type in card_types:
                    type_counts[card_type] = type_counts.get(card_type, 0) + dc.quantity
        
        # Mana curve
        mana_curve = {}
        for dc in main_cards:
            cmc = int(dc.card.cmc) if dc.card.cmc else 0
            cmc_key = str(min(cmc, 7))  # Cap at 7+ for curve
            if cmc >= 7:
                cmc_key = "7+"
            mana_curve[cmc_key] = mana_curve.get(cmc_key, 0) + dc.quantity
        
        return {
            "total_cards": total_cards,
            "average_cmc": round(average_cmc, 2),
            "color_distribution": color_counts,
            "type_distribution": type_counts,
            "mana_curve": mana_curve,
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert deck to dictionary for API responses."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "format": self.format,
            "archetype": self.archetype,
            "colors": self.colors,
            "is_public": self.is_public,
            "is_legal": self.is_legal,
            "validation_errors": self.validation_errors,
            "total_cards": self.total_cards,
            "main_deck_size": self.main_deck_size,
            "sideboard_size": self.sideboard_size,
            "average_cmc": self.average_cmc,
            "owner_id": self.owner_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

class DeckCard(Base):
    """
    Junction table for deck-card relationships with quantities.
    
    Represents cards in a deck with their quantities and zones
    (main deck, sideboard).
    """
    __tablename__ = "deck_cards"
    
    id = Column(Integer, primary_key=True, index=True)
    deck_id = Column(Integer, ForeignKey("decks.id"), nullable=False)
    card_id = Column(String, ForeignKey("cards.id"), nullable=False)
    
    quantity = Column(Integer, nullable=False, default=1)
    is_sideboard = Column(Boolean, nullable=False, default=False)  # False for main deck, True for sideboard
    
    # Timestamps
    added_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    deck = relationship("Deck", back_populates="deck_cards")
    card = relationship("Card", back_populates="deck_cards")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_deck_card_lookup', 'deck_id', 'card_id', 'is_sideboard'),
    )
    
    def __repr__(self):
        return f"<DeckCard(deck_id={self.deck_id}, card_id='{self.card_id}', quantity={self.quantity})>"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert deck card to dictionary for API responses."""
        return {
            "id": self.id,
            "deck_id": self.deck_id,
            "card_id": self.card_id,
            "quantity": self.quantity,
            "is_sideboard": self.is_sideboard,
            "card": self.card.to_dict() if self.card else None,
            "added_at": self.added_at.isoformat() if self.added_at else None,
        }
