"""
Filename: password_reset.py
Purpose: Password reset OTP model - stores temporary OTPs for password reset verification.
Created by: Shubham Chaudhary
Created on: 05 March 2026
Last Updated on: 05 March 2026
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from app.db.base import Base


class PasswordResetOTP(Base):
    """
    Password Reset OTP model - stores temporary OTPs for password reset.
    
    Table: password_reset_otps
    
    Attributes:
        id: Primary key
        phone_number: Phone number requesting reset
        otp: 6-digit OTP code
        is_used: Whether OTP has been used
        created_at: OTP generation timestamp
        expires_at: OTP expiration timestamp (2 minutes from creation)
    """
    __tablename__ = "password_reset_otps"

    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String, index=True)
    otp = Column(String(6))
    is_used = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))
