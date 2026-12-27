"""
Filename: booking.py
Purpose: Booking database model - defines the bookings table schema.
         Tracks parking reservations including payment status.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 28 February 2026
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.base import Base


class Booking(Base):
    """
    Booking model - represents a parking slot reservation.
    
    Table: bookings
    
    Attributes:
        id: Primary key
        user_id: Foreign key to User who made the booking
        slot_id: Foreign key to reserved ParkingSlot
        start_time: Booking start timestamp
        end_time: Booking end timestamp
        status: Booking status (BOOKED, CANCELLED, COMPLETED)
        payment_status: Payment status (PENDING, COMPLETED, FAILED)
        razorpay_order_id: Razorpay order reference
        razorpay_payment_id: Razorpay payment reference
        qr_code_data: QR code data for the booking (e.g., "BOOKING|id|user_id|slot_id")
        created_at: Record creation timestamp
    """
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))         # Who booked
    slot_id = Column(Integer, ForeignKey("parking_slots.id")) # Which slot
    start_time = Column(DateTime(timezone=True))               # Parking start
    end_time = Column(DateTime(timezone=True))                 # Parking end
    status = Column(String, default="BOOKED")                  # BOOKED, CANCELLED, COMPLETED
    payment_status = Column(String, default="PENDING")         # PENDING, COMPLETED, FAILED
    razorpay_order_id = Column(String, nullable=True)          # Payment order ID
    razorpay_payment_id = Column(String, nullable=True)        # Payment transaction ID
    qr_code_data = Column(String, nullable=True)               # QR code data
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User")
    slot = relationship("ParkingSlot")
