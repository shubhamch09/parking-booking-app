"""
Filename: user.py
Purpose: User database model - defines the users table schema.
         Stores user authentication data and profile information.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 28 February 2026
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.db.base import Base


class User(Base):
    """
    User model - represents registered users in the system.
    
    Table: users
    
    Attributes:
        id: Primary key
        name: User's full name
        phone_number: Unique phone number for login
        email: Optional email address
        hashed_password: Bcrypt hashed password
        is_active: Account status flag
        created_at: Registration timestamp
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)                         # User's full name
    phone_number = Column(String, unique=True, index=True)  # Used for login
    email = Column(String, unique=True, index=True, nullable=True)
    hashed_password = Column(String)  # Bcrypt hashed, never store plain text
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
