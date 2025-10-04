"""
Saved Search model for MTG Master Suite.

Allows users to save frequently used search queries.
"""

from typing import Dict, Any
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class SavedSearch(Base):
    """
    Saved search query model.
    
    Stores user search queries for quick access.
    """
    __tablename__ = "saved_searches"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)  # User-defined search name
    description = Column(Text)  # Optional description
    
    # Search parameters stored as JSON
    query = Column(String)  # Main search query
    filters = Column(JSON)  # Filter parameters (colors, cmc, types, etc.)
    
    # Metadata
    times_used = Column(Integer, default=0)  # Usage count
    is_favorite = Column(Boolean, default=False)  # Favorite status
    
    # Ownership
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_used_at = Column(DateTime)
    
    # Relationships
    user = relationship("User", backref="saved_searches")
    
    def __repr__(self):
        return f"<SavedSearch(name='{self.name}', user_id={self.user_id})>"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert saved search to dictionary for API responses."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "query": self.query,
            "filters": self.filters,
            "times_used": self.times_used,
            "is_favorite": self.is_favorite,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "last_used_at": self.last_used_at.isoformat() if self.last_used_at else None
        }

