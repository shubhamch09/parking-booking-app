"""
Filename: parking_slot.py
Purpose: ParkingSlot database model - defines the parking_slots table schema.
         Represents individual parking spaces within a parking lot.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 28 February 2026
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base


class ParkingSlot(Base):
    """
    ParkingSlot model - represents an individual parking space.
    
    Table: parking_slots
    
    Attributes:
        id: Primary key
        lot_id: Foreign key to parent ParkingLot
        slot_number: Slot identifier (e.g., "A1", "B5")
        is_available: True if slot can be booked
        locked_until: Temporary lock expiry time (prevents double booking)
        price_per_hour: Hourly parking rate
    """
    __tablename__ = "parking_slots"

    id = Column(Integer, primary_key=True, index=True)
    lot_id = Column(Integer, ForeignKey("parking_lots.id"))  # Parent lot
    slot_number = Column(String, index=True)                  # e.g., "A1", "B5"
    is_available = Column(Boolean, default=True)              # Availability status
    locked_until = Column(DateTime(timezone=True), nullable=True)  # Temp lock for booking
    price_per_hour = Column(Float)                            # Hourly rate in currency

    # Relationships
    lot = relationship("ParkingLot")
