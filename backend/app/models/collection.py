"""
Collection models for MTG Master Suite.

Represents user card collections with quantities, conditions,
and acquisition information.
"""

from typing import List, Dict, Any, Optional
from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base

class Collection(Base):
    """
    User collection model.
    
    Represents a named collection of cards owned by a user.
    Users can have multiple collections (main, trade binder, etc.).
    """
    __tablename__ = "collections"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String)
    
    # Collection metadata
    is_primary = Column(String, default=False)  # Primary collection for deck building
    total_cards = Column(Integer, default=0)  # Cached count
    total_value = Column(Float, default=0.0)  # Cached value in USD
    
    # Ownership and timestamps
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="collections")
    collection_cards = relationship("CollectionCard", back_populates="collection", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Collection(name='{self.name}', owner_id={self.owner_id})>"
    
    def get_card_quantity(self, card_id: str, condition: str = None) -> int:
        """Get total quantity of a specific card in the collection."""
        total = 0
        for cc in self.collection_cards:
            if cc.card_id == card_id:
                if condition is None or cc.condition == condition:
                    total += cc.quantity
        return total
    
    def calculate_value(self) -> float:
        """Calculate total collection value."""
        total_value = 0.0
        for cc in self.collection_cards:
            if cc.card and cc.card.prices:
                # Use USD price from card data
                card_price = cc.card.prices.get('usd', 0.0)
                if card_price:
                    # Apply condition modifier
                    condition_multiplier = {
                        'NM': 1.0,
                        'LP': 0.85,
                        'MP': 0.7,
                        'HP': 0.5,
                        'DMG': 0.25
                    }.get(cc.condition, 1.0)
                    
                    total_value += float(card_price) * cc.quantity * condition_multiplier
        
        return round(total_value, 2)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert collection to dictionary for API responses."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "is_primary": self.is_primary,
            "total_cards": self.total_cards,
            "total_value": self.total_value,
            "owner_id": self.owner_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

class CollectionCard(Base):
    """
    Junction table for collection-card relationships.
    
    Represents cards in a collection with quantities, conditions,
    and acquisition information.
    """
    __tablename__ = "collection_cards"
    
    id = Column(Integer, primary_key=True, index=True)
    collection_id = Column(Integer, ForeignKey("collections.id"), nullable=False)
    card_id = Column(String, ForeignKey("cards.id"), nullable=False)
    
    quantity = Column(Integer, nullable=False, default=1)
    condition = Column(String, nullable=False, default="NM")  # NM, LP, MP, HP, DMG
    
    # Acquisition information
    acquired_price = Column(Float)  # Price paid when acquired
    acquired_date = Column(DateTime)
    acquired_source = Column(String)  # "store", "trade", "gift", etc.
    
    # Market tracking
    current_price = Column(Float)  # Cached current market price
    price_updated_at = Column(DateTime)
    
    # Notes and tags
    notes = Column(String)
    tags = Column(String)  # Comma-separated tags
    
    # Timestamps
    added_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    collection = relationship("Collection", back_populates="collection_cards")
    card = relationship("Card", back_populates="collection_cards")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_collection_card_lookup', 'collection_id', 'card_id'),
        Index('idx_collection_condition', 'collection_id', 'condition'),
    )
    
    def __repr__(self):
        return f"<CollectionCard(collection_id={self.collection_id}, card_id='{self.card_id}', quantity={self.quantity})>"
    
    @property
    def condition_multiplier(self) -> float:
        """Get price multiplier based on condition."""
        multipliers = {
            'NM': 1.0,    # Near Mint
            'LP': 0.85,   # Lightly Played
            'MP': 0.7,    # Moderately Played
            'HP': 0.5,    # Heavily Played
            'DMG': 0.25   # Damaged
        }
        return multipliers.get(self.condition, 1.0)
    
    @property
    def estimated_value(self) -> float:
        """Calculate estimated value of this collection entry."""
        if not self.card or not self.card.prices:
            return 0.0
        
        card_price = self.card.prices.get('usd', 0.0)
        if not card_price:
            return 0.0
        
        return float(card_price) * self.quantity * self.condition_multiplier
    
    @property
    def profit_loss(self) -> Optional[float]:
        """Calculate profit/loss if acquisition price is known."""
        if not self.acquired_price or not self.current_price:
            return None
        
        current_value = self.current_price * self.quantity * self.condition_multiplier
        acquisition_cost = self.acquired_price * self.quantity
        
        return round(current_value - acquisition_cost, 2)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert collection card to dictionary for API responses."""
        return {
            "id": self.id,
            "collection_id": self.collection_id,
            "card_id": self.card_id,
            "quantity": self.quantity,
            "condition": self.condition,
            "acquired_price": self.acquired_price,
            "acquired_date": self.acquired_date.isoformat() if self.acquired_date else None,
            "acquired_source": self.acquired_source,
            "current_price": self.current_price,
            "price_updated_at": self.price_updated_at.isoformat() if self.price_updated_at else None,
            "notes": self.notes,
            "tags": self.tags.split(",") if self.tags else [],
            "estimated_value": self.estimated_value,
            "profit_loss": self.profit_loss,
            "card": self.card.to_dict() if self.card else None,
            "added_at": self.added_at.isoformat() if self.added_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
