"""
Card model for MTG Master Suite.

Represents Magic: The Gathering cards with all relevant properties
and relationships for deck building and collection management.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, JSON, DateTime, Index
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base

class Card(Base):
    """
    Magic: The Gathering card model.
    
    Stores comprehensive card information from Scryfall API
    including multiface cards, split cards, and all card types.
    """
    __tablename__ = "cards"
    
    # Primary identification
    id = Column(String, primary_key=True, index=True)  # Scryfall ID
    oracle_id = Column(String, index=True)  # Oracle ID for all printings
    name = Column(String, nullable=False, index=True)
    
    # Basic properties
    mana_cost = Column(String)  # {3}{R}{R}
    cmc = Column(Float, default=0.0, index=True)  # Converted mana cost
    type_line = Column(String, index=True)  # "Creature — Dragon"
    oracle_text = Column(Text)  # Rules text
    
    # Card characteristics
    colors = Column(JSON)  # ["R", "G"]
    color_identity = Column(JSON)  # ["R", "G"] 
    keywords = Column(JSON)  # ["Flying", "Trample"]
    
    # Creature stats
    power = Column(String)  # "4", "*", "1+*"
    toughness = Column(String)  # "4", "*", "1+*"
    
    # Set information
    set_code = Column(String, index=True)  # "DOM"
    set_name = Column(String)  # "Dominaria"
    collector_number = Column(String)  # "123"
    rarity = Column(String, index=True)  # "rare", "mythic", etc.
    
    # Images and layout
    image_uris = Column(JSON)  # Various image URLs
    card_faces = Column(JSON)  # For double-faced cards
    layout = Column(String)  # "normal", "transform", "split", etc.
    
    # Legality
    legalities = Column(JSON)  # Format legality dict
    
    # Pricing (cached from external APIs)
    prices = Column(JSON)  # Price data from various sources
    price_updated_at = Column(DateTime)
    
    # Metadata
    released_at = Column(DateTime)
    scryfall_uri = Column(String)
    rulings_uri = Column(String)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    deck_cards = relationship("DeckCard", back_populates="card")
    collection_cards = relationship("CollectionCard", back_populates="card")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_card_search', 'name', 'type_line'),
        Index('idx_card_format', 'set_code', 'rarity'),
        Index('idx_card_colors', 'cmc'),
    )
    
    def __repr__(self):
        return f"<Card(name='{self.name}', set='{self.set_code}')>"
    
    @property
    def is_creature(self) -> bool:
        """Check if card is a creature."""
        return "Creature" in (self.type_line or "")
    
    @property
    def is_land(self) -> bool:
        """Check if card is a land."""
        return "Land" in (self.type_line or "")
    
    @property
    def is_spell(self) -> bool:
        """Check if card is a spell (non-land, non-creature)."""
        return not self.is_land and not self.is_creature
    
    @property
    def color_count(self) -> int:
        """Number of colors in the card's color identity."""
        return len(self.color_identity or [])
    
    @property
    def is_multicolored(self) -> bool:
        """Check if card is multicolored."""
        return self.color_count > 1
    
    def is_legal_in_format(self, format_name: str) -> bool:
        """Check if card is legal in a specific format."""
        if not self.legalities:
            return False
        return self.legalities.get(format_name.lower()) == "legal"
    
    def get_image_url(self, size: str = "normal") -> Optional[str]:
        """Get card image URL for specified size."""
        if not self.image_uris:
            return None
        return self.image_uris.get(size)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert card to dictionary for API responses."""
        return {
            "id": self.id,
            "oracle_id": self.oracle_id,
            "name": self.name,
            "mana_cost": self.mana_cost,
            "cmc": self.cmc,
            "type_line": self.type_line,
            "oracle_text": self.oracle_text,
            "colors": self.colors,
            "color_identity": self.color_identity,
            "keywords": self.keywords,
            "power": self.power,
            "toughness": self.toughness,
            "set_code": self.set_code,
            "set_name": self.set_name,
            "collector_number": self.collector_number,
            "rarity": self.rarity,
            "image_uris": self.image_uris,
            "card_faces": self.card_faces,
            "layout": self.layout,
            "legalities": self.legalities,
            "prices": self.prices,
            "released_at": self.released_at.isoformat() if self.released_at else None,
            "scryfall_uri": self.scryfall_uri,
        }
