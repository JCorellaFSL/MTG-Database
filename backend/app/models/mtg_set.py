"""
MTG Set model for MTG Master Suite.

Represents Magic: The Gathering sets with metadata and release information.
"""

from typing import Optional, Dict, Any
from sqlalchemy import Column, String, DateTime, Integer, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class MTGSet(Base):
    """
    Magic: The Gathering set model.
    
    Stores comprehensive set information from Scryfall API.
    """
    __tablename__ = "mtg_sets"
    
    # Primary identification
    id = Column(String, primary_key=True, index=True)  # Scryfall set ID
    code = Column(String, unique=True, nullable=False, index=True)  # Set code (e.g., "DOM")
    name = Column(String, nullable=False, index=True)  # Set name
    
    # Set metadata
    set_type = Column(String, index=True)  # core, expansion, masters, etc.
    released_at = Column(DateTime, index=True)  # Release date
    block_code = Column(String)  # Block code if part of a block
    block = Column(String)  # Block name
    parent_set_code = Column(String)  # Parent set code if applicable
    
    # Card counts
    card_count = Column(Integer, default=0)  # Number of cards in set
    printed_size = Column(Integer)  # Printed size (including promos)
    
    # Digital availability
    digital = Column(Boolean, default=False)  # Available on MTGO/Arena
    foil_only = Column(Boolean, default=False)  # Foil-only set
    nonfoil_only = Column(Boolean, default=False)  # Non-foil only set
    
    # Icons and images
    icon_svg_uri = Column(String)  # Set icon SVG
    
    # URIs
    scryfall_uri = Column(String)  # Set page on Scryfall
    uri = Column(String)  # API URI
    search_uri = Column(String)  # Search URI for cards in set
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<MTGSet(code='{self.code}', name='{self.name}')>"
    
    @property
    def is_released(self) -> bool:
        """Check if set has been released."""
        if not self.released_at:
            return False
        return self.released_at <= datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert set to dictionary for API responses."""
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "set_type": self.set_type,
            "released_at": self.released_at.isoformat() if self.released_at else None,
            "block_code": self.block_code,
            "block": self.block,
            "parent_set_code": self.parent_set_code,
            "card_count": self.card_count,
            "printed_size": self.printed_size,
            "digital": self.digital,
            "foil_only": self.foil_only,
            "nonfoil_only": self.nonfoil_only,
            "icon_svg_uri": self.icon_svg_uri,
            "scryfall_uri": self.scryfall_uri,
            "uri": self.uri,
            "search_uri": self.search_uri,
            "is_released": self.is_released
        }

