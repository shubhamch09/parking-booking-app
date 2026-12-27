"""
Filename: main.py
Purpose: FastAPI application entry point - initializes the API server and registers all routes.
         This is the main file that uvicorn runs to start the backend server.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 28 February 2026
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import auth, parking, booking, payment, user

# Import all models to ensure they're registered with SQLAlchemy
from app.models import User, ParkingLot, ParkingSlot, Booking, PasswordResetOTP, LoginOTP

# Initialize FastAPI application
app = FastAPI(
    title="Parking Booking API",
    version="1.0.0",
    description="Backend API for Parkly - A parking spot booking application"
)

# Add CORS middleware to allow mobile app requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# Register API routers
# Each router handles a specific domain of the application
app.include_router(auth.router, prefix="/auth", tags=["auth"])           # Authentication endpoints
app.include_router(parking.router, prefix="/parking", tags=["parking"])  # Parking lot/slot endpoints
app.include_router(booking.router, prefix="/booking", tags=["booking"])  # Booking management endpoints
app.include_router(payment.router, prefix="/payment", tags=["payment"])  # Payment processing endpoints
app.include_router(user.router, prefix="/user", tags=["user"])           # User profile endpoints


@app.get("/")
def read_root():
    """Root endpoint - API health check"""
    return {"message": "Welcome to Parking Booking API"}
