"""
Filename: auth.py
Purpose: Authentication API routes - handles user registration, login, and password reset.
         Issues JWT tokens for authenticated users.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 05 March 2026
"""

import random
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db.session import get_db
from app.models.user import User
from app.models.password_reset import PasswordResetOTP
from app.models.login_otp import LoginOTP
from app.core.security import get_password_hash, verify_password, create_access_token

router = APIRouter()


class UserCreate(BaseModel):
    """Request schema for user registration"""
    phone_number: str
    password: str


class UserLogin(BaseModel):
    """Request schema for user login"""
    phone_number: str
    password: str


@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user.
    
    Args:
        user: UserCreate schema with phone_number and password
        db: Database session (injected)
    
    Returns:
        Success message on registration
    
    Raises:
        HTTPException 400: If phone number is already registered
    """
    # Check if user already exists
    db_user = db.query(User).filter(User.phone_number == user.phone_number).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Phone number already registered")
    
    # Hash password and create user
    hashed_password = get_password_hash(user.password)
    new_user = User(phone_number=user.phone_number, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User registered successfully"}


@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    """
    Authenticate user and issue JWT token.
    
    Args:
        user: UserLogin schema with phone_number and password
        db: Database session (injected)
    
    Returns:
        JWT access token on successful login
    
    Raises:
        HTTPException 401: If credentials are invalid
    """
    # Find user by phone number
    db_user = db.query(User).filter(User.phone_number == user.phone_number).first()
    
    # Verify password
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create and return JWT token
    access_token = create_access_token(data={"sub": str(db_user.id)})
    return {"access_token": access_token, "token_type": "bearer"}


class ForgotPasswordRequest(BaseModel):
    """Request schema for forgot password - initiate OTP"""
    phone_number: str


class VerifyOTPRequest(BaseModel):
    """Request schema for OTP verification"""
    phone_number: str
    otp: str


class ResetPasswordRequest(BaseModel):
    """Request schema for password reset"""
    phone_number: str
    otp: str
    new_password: str


@router.post("/forgot-password")
def forgot_password(request: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """
    Initiate password reset by generating OTP.
    
    Args:
        request: ForgotPasswordRequest with phone_number
        db: Database session (injected)
    
    Returns:
        Success message (OTP sent to phone - for dev, OTP is also returned)
    
    Raises:
        HTTPException 404: If phone number is not registered
    """
    # Check if user exists
    db_user = db.query(User).filter(User.phone_number == request.phone_number).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Phone number not registered")
    
    # Generate 6-digit OTP
    otp = str(random.randint(100000, 999999))
    
    # Set expiration time (2 minutes from now)
    created_at = datetime.utcnow()
    expires_at = created_at + timedelta(minutes=2)
    
    # Invalidate any existing OTPs for this phone
    db.query(PasswordResetOTP).filter(
        PasswordResetOTP.phone_number == request.phone_number,
        PasswordResetOTP.is_used == False
    ).update({"is_used": True})
    
    # Create new OTP record
    otp_record = PasswordResetOTP(
        phone_number=request.phone_number,
        otp=otp,
        expires_at=expires_at
    )
    db.add(otp_record)
    db.commit()
    
    # In production, send OTP via SMS here
    # For development, return OTP in response
    return {
        "message": "OTP sent successfully",
        "otp": otp,  # Remove this in production!
        "expires_in_seconds": 120,
        "expires_at": expires_at.isoformat()
    }


@router.post("/verify-otp")
def verify_otp(request: VerifyOTPRequest, db: Session = Depends(get_db)):
    """
    Verify OTP for password reset.
    
    Args:
        request: VerifyOTPRequest with phone_number and otp
        db: Database session (injected)
    
    Returns:
        Success message if OTP is valid
    
    Raises:
        HTTPException 400: If OTP is invalid or expired
    """
    # Find valid OTP
    otp_record = db.query(PasswordResetOTP).filter(
        PasswordResetOTP.phone_number == request.phone_number,
        PasswordResetOTP.otp == request.otp,
        PasswordResetOTP.is_used == False,
        PasswordResetOTP.expires_at > datetime.utcnow()
    ).first()
    
    if not otp_record:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
    
    return {"message": "OTP verified successfully", "valid": True}


@router.post("/reset-password")
def reset_password(request: ResetPasswordRequest, db: Session = Depends(get_db)):
    """
    Reset password using verified OTP.
    
    Args:
        request: ResetPasswordRequest with phone_number, otp, and new_password
        db: Database session (injected)
    
    Returns:
        Success message on password reset
    
    Raises:
        HTTPException 400: If OTP is invalid, expired, or password is too short
    """
    # Validate password length
    if len(request.new_password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
    
    # Find and validate OTP
    otp_record = db.query(PasswordResetOTP).filter(
        PasswordResetOTP.phone_number == request.phone_number,
        PasswordResetOTP.otp == request.otp,
        PasswordResetOTP.is_used == False,
        PasswordResetOTP.expires_at > datetime.utcnow()
    ).first()
    
    if not otp_record:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
    
    # Mark OTP as used
    otp_record.is_used = True
    
    # Update user password
    db_user = db.query(User).filter(User.phone_number == request.phone_number).first()
    db_user.hashed_password = get_password_hash(request.new_password)
    
    db.commit()
    
    return {"message": "Password reset successfully"}

class RequestLoginOTPRequest(BaseModel):
    """Request schema for requesting login OTP"""
    phone_number: str


class LoginWithOTPRequest(BaseModel):
    """Request schema for login with OTP"""
    phone_number: str
    otp: str


@router.post("/request-login-otp")
def request_login_otp(request: RequestLoginOTPRequest, db: Session = Depends(get_db)):
    """
    Request OTP for passwordless login.
    
    Args:
        request: RequestLoginOTPRequest with phone_number
        db: Database session (injected)
    
    Returns:
        Success message (OTP sent to phone - for dev, OTP is also returned)
    
    Raises:
        HTTPException 404: If phone number is not registered
    """
    # Check if user exists
    db_user = db.query(User).filter(User.phone_number == request.phone_number).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Phone number not registered. Please register first.")
    
    # Generate 6-digit OTP
    otp = str(random.randint(100000, 999999))
    
    # Set expiration time (2 minutes from now)
    created_at = datetime.utcnow()
    expires_at = created_at + timedelta(minutes=2)
    
    # Invalidate any existing OTPs for this phone
    db.query(LoginOTP).filter(
        LoginOTP.phone_number == request.phone_number,
        LoginOTP.is_used == False
    ).update({"is_used": True})
    
    # Create new OTP record
    otp_record = LoginOTP(
        phone_number=request.phone_number,
        otp=otp,
        expires_at=expires_at
    )
    db.add(otp_record)
    db.commit()
    
    # In production, send OTP via SMS here
    # For development, return OTP in response
    return {
        "message": "OTP sent successfully",
        "otp": otp,  # Remove this in production!
        "expires_in_seconds": 120,
        "expires_at": expires_at.isoformat()
    }


@router.post("/login-otp")
def login_with_otp(request: LoginWithOTPRequest, db: Session = Depends(get_db)):
    """
    Login using OTP (passwordless authentication).
    
    Args:
        request: LoginWithOTPRequest with phone_number and otp
        db: Database session (injected)
    
    Returns:
        JWT access token on successful login
    
    Raises:
        HTTPException 400: If OTP is invalid or expired
        HTTPException 404: If user not found
    """
    # Find user
    db_user = db.query(User).filter(User.phone_number == request.phone_number).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Find and validate OTP
    otp_record = db.query(LoginOTP).filter(
        LoginOTP.phone_number == request.phone_number,
        LoginOTP.otp == request.otp,
        LoginOTP.is_used == False,
        LoginOTP.expires_at > datetime.utcnow()
    ).first()
    
    if not otp_record:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
    
    # Mark OTP as used
    otp_record.is_used = True
    db.commit()
    
    # Create and return JWT token
    access_token = create_access_token(data={"sub": str(db_user.id)})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "message": "Login successful"
    }