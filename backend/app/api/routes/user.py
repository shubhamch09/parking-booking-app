"""
Filename: user.py
Purpose: User API routes - handles user profile and account management
Created by: Shubham Chaudhary
Created on: 8 April 2026
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User

router = APIRouter()


@router.get("/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    Get user profile information by ID.
    
    Args:
        user_id: The ID of the user
        db: Database session (injected)
    
    Returns:
        User object with profile data (without sensitive info like password)
    
    Raises:
        HTTPException 404: If user not found
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone_number,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


@router.put("/{user_id}")
def update_user(user_id: int, name: str = None, email: str = None, phone: str = None, db: Session = Depends(get_db)):
    """
    Update user profile information.
    
    Args:
        user_id: The ID of the user
        name: Updated name (optional)
        email: Updated email (optional)
        phone: Updated phone (optional)
        db: Database session (injected)
    
    Returns:
        Updated user object
    
    Raises:
        HTTPException 404: If user not found
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if name:
        user.name = name
    if email:
        user.email = email
    if phone:
        user.phone_number = phone
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone_number,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }
