"""
Filename: parking_lot.py
Purpose: ParkingLot database model - defines the parking_lots table schema.
         Stores information about parking facilities including location and capacity.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 28 February 2026
"""

from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base


class ParkingLot(Base):
    """
    ParkingLot model - represents a parking facility.
    
    Table: parking_lots
    
    Attributes:
        id: Primary key
        name: Display name of the parking lot
        latitude: GPS latitude coordinate
        longitude: GPS longitude coordinate
        address: Human-readable address
        owner_id: Foreign key to the owner (User)
        total_slots: Total number of parking spaces
    """
    __tablename__ = "parking_lots"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)  # Parking lot name
    latitude = Column(Float)           # GPS coordinates for map display
    longitude = Column(Float)
    address = Column(String)           # Human-readable address
    owner_id = Column(Integer, ForeignKey("users.id"))  # Lot owner
    total_slots = Column(Integer)      # Total parking capacity

    # Relationships
    owner = relationship("User")
