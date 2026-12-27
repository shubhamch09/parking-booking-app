#!/usr/bin/env python3
"""
Filename: create_sample_data.py
Purpose: Database seeding script - populates the database with test data.
         Creates sample users, parking lots, and slots for development/testing.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 28 February 2026

Usage:
    ./venv/bin/python create_sample_data.py

Test Credentials:
    Phone: 1234567890
    Password: password123
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.db.session import SessionLocal
from app.models.user import User
from app.models.parking_lot import ParkingLot
from app.models.parking_slot import ParkingSlot
from app.core.security import get_password_hash


def create_sample_data():
    """
    Populate database with sample data for testing.
    
    Creates:
        - 1 test user (phone: 1234567890, password: password123)
        - 3 parking lots in Delhi area
        - Multiple parking slots for each lot
    """
    db = SessionLocal()
    try:
        # Create sample user with hashed password
        hashed_password = get_password_hash("password123")
        user = User(
            phone_number="1234567890",
            email="user@example.com",
            hashed_password=hashed_password,
            is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        # Sample parking lots data with San Francisco coordinates
        lots_data = [
            {
                "name": "Downtown SF Parking",
                "latitude": 37.7858,
                "longitude": -122.4064,
                "address": "Market Street, San Francisco",
                "total_slots": 50
            },
            {
                "name": "Financial District Parking",
                "latitude": 37.7858,
                "longitude": -122.4064,
                "address": "Financial District, San Francisco",
                "total_slots": 100
            },
            {
                "name": "Civic Center Parking",
                "latitude": 37.7858,
                "longitude": -122.4064,
                "address": "Civic Center, San Francisco",
                "total_slots": 30
            }
        ]

        # Create parking lots and their slots
        for lot_data in lots_data:
            lot = ParkingLot(
                **lot_data,
                owner_id=user.id
            )
            db.add(lot)
            db.commit()
            db.refresh(lot)

            # Create slots for each lot (A1-A10, B1-B10, etc.)
            for i in range(1, lot_data["total_slots"] + 1):
                slot = ParkingSlot(
                    lot_id=lot.id,
                    slot_number=f"{chr(65 + (i-1)//10)}{(i-1)%10 + 1}",
                    is_available=True,
                    price_per_hour=10.0
                )
                db.add(slot)

            db.commit()

        print("Sample data created successfully!")
        print("Login with: phone=1234567890, password=password123")

    except Exception as e:
        print(f"Error creating sample data: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    create_sample_data()