"""
Filename: login_otp.py
Purpose: Login OTP model - stores temporary OTPs for passwordless login verification.
Created by: Shubham Chaudhary
Created on: 05 March 2026
Last Updated on: 05 March 2026
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from app.db.base import Base


class LoginOTP(Base):
    """
    Login OTP model - stores temporary OTPs for passwordless login.
    
    Table: login_otps
    
    Attributes:
        id: Primary key
        phone_number: Phone number requesting login
        otp: 6-digit OTP code
        is_used: Whether OTP has been used
        created_at: OTP generation timestamp
        expires_at: OTP expiration timestamp (2 minutes from creation)
    """
    __tablename__ = "login_otps"

    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String, index=True)
    otp = Column(String(6))
    is_used = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))
