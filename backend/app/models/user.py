"""
User model for MTG Master Suite.

Basic user management for collection and deck ownership.
"""

from typing import List
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base

class User(Base):
    """User model for application authentication and data ownership."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    
    # User preferences
    display_name = Column(String)
    preferred_format = Column(String, default="standard")
    theme = Column(String, default="mtg")
    
    # Account status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime)
    
    # Relationships
    decks = relationship("Deck", back_populates="owner")
    collections = relationship("Collection", back_populates="owner")
    
    def __repr__(self):
        return f"<User(username='{self.username}')>"
