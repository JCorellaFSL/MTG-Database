"""
Users API endpoints for MTG Master Suite.

Provides basic user management endpoints. 
Full authentication will be implemented in future phases.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel, EmailStr

from ..core.database import get_db
from ..models.user import User

router = APIRouter()

# Pydantic models for request/response
class CreateUserRequest(BaseModel):
    username: str
    email: Optional[EmailStr] = None
    display_name: Optional[str] = None
    preferred_format: str = "standard"

class UpdateUserRequest(BaseModel):
    email: Optional[EmailStr] = None
    display_name: Optional[str] = None
    preferred_format: Optional[str] = None
    theme: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    username: str
    email: Optional[str]
    display_name: Optional[str]
    preferred_format: str
    theme: str
    is_active: bool
    created_at: str

@router.get("/")
async def get_users(
    db: AsyncSession = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(50, ge=1, le=100, description="Number of users to return"),
):
    """
    Get all users with pagination.
    
    - **skip**: Number of users to skip for pagination
    - **limit**: Maximum number of users to return
    """
    try:
        query = select(User).offset(skip).limit(limit)
        result = await db.execute(query)
        users = result.scalars().all()
        
        return {
            "users": [
                {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "display_name": user.display_name,
                    "preferred_format": user.preferred_format,
                    "theme": user.theme,
                    "is_active": user.is_active,
                    "created_at": user.created_at.isoformat() if user.created_at else None
                }
                for user in users
            ],
            "total": len(users),
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving users: {str(e)}")

@router.post("/")
async def create_user(user_data: CreateUserRequest, db: AsyncSession = Depends(get_db)):
    """
    Create a new user.
    
    Note: This is a simplified endpoint for Phase 0.
    Full authentication will be added in later phases.
    """
    try:
        # Check if username already exists
        result = await db.execute(select(User).where(User.username == user_data.username))
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already exists")
        
        # Check if email already exists (if provided)
        if user_data.email:
            result = await db.execute(select(User).where(User.email == user_data.email))
            existing_email = result.scalar_one_or_none()
            
            if existing_email:
                raise HTTPException(status_code=400, detail="Email already exists")
        
        # Create new user
        user = User(
            username=user_data.username,
            email=user_data.email,
            display_name=user_data.display_name or user_data.username,
            preferred_format=user_data.preferred_format,
            is_active=True,
            is_verified=False
        )
        
        db.add(user)
        await db.commit()
        await db.refresh(user)
        
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "display_name": user.display_name,
            "preferred_format": user.preferred_format,
            "theme": user.theme,
            "is_active": user.is_active,
            "created_at": user.created_at.isoformat() if user.created_at else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")

@router.get("/{user_id}")
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get a specific user by ID.
    
    - **user_id**: The ID of the user
    """
    try:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "display_name": user.display_name,
            "preferred_format": user.preferred_format,
            "theme": user.theme,
            "is_active": user.is_active,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None,
            "last_login": user.last_login.isoformat() if user.last_login else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving user: {str(e)}")

@router.put("/{user_id}")
async def update_user(user_id: int, user_data: UpdateUserRequest, db: AsyncSession = Depends(get_db)):
    """
    Update a user's information.
    
    - **user_id**: The ID of the user
    """
    try:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Update fields if provided
        if user_data.email is not None:
            # Check if email is already taken by another user
            email_check = await db.execute(
                select(User).where(User.email == user_data.email, User.id != user_id)
            )
            if email_check.scalar_one_or_none():
                raise HTTPException(status_code=400, detail="Email already in use")
            user.email = user_data.email
            
        if user_data.display_name is not None:
            user.display_name = user_data.display_name
        if user_data.preferred_format is not None:
            user.preferred_format = user_data.preferred_format
        if user_data.theme is not None:
            user.theme = user_data.theme
        
        await db.commit()
        await db.refresh(user)
        
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "display_name": user.display_name,
            "preferred_format": user.preferred_format,
            "theme": user.theme,
            "is_active": user.is_active,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating user: {str(e)}")

@router.delete("/{user_id}")
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    """
    Delete a user.
    
    Note: This will also delete all associated decks and collections.
    
    - **user_id**: The ID of the user
    """
    try:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        await db.delete(user)
        await db.commit()
        
        return {"message": "User deleted successfully", "user_id": user_id}
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting user: {str(e)}")

@router.get("/{user_id}/decks")
async def get_user_decks(user_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get all decks owned by a specific user.
    
    - **user_id**: The ID of the user
    """
    try:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {
            "user_id": user_id,
            "username": user.username,
            "decks": [deck.to_dict() for deck in user.decks],
            "total_decks": len(user.decks)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving user decks: {str(e)}")

@router.get("/{user_id}/collections")
async def get_user_collections(user_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get all collections owned by a specific user.
    
    - **user_id**: The ID of the user
    """
    try:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {
            "user_id": user_id,
            "username": user.username,
            "collections": [collection.to_dict() for collection in user.collections],
            "total_collections": len(user.collections)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving user collections: {str(e)}")

@router.get("/stats/summary")
async def get_user_stats(db: AsyncSession = Depends(get_db)):
    """
    Get overall user statistics.
    """
    try:
        # Count total users
        total_result = await db.execute(select(func.count(User.id)))
        total_users = total_result.scalar()
        
        # Count active users
        active_result = await db.execute(
            select(func.count(User.id)).where(User.is_active == True)
        )
        active_users = active_result.scalar()
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "inactive_users": total_users - active_users
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting user stats: {str(e)}")

