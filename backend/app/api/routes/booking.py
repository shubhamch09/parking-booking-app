"""
Filename: booking.py
Purpose: Booking API routes - handles parking slot reservation and booking management.
         Integrates with Razorpay for payment processing.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 28 February 2026
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from app.db.session import get_db
from app.models.booking import Booking
from app.models.parking_slot import ParkingSlot
from app.services.booking_service import lock_slot, unlock_slot
from app.services.payment_service import create_order as create_razorpay_order

router = APIRouter()


class BookingCreate(BaseModel):
    """Request schema for creating a new booking"""
    slot_id: int
    start_time: datetime
    end_time: datetime
    user_id: int


@router.post("/create")
def create_booking(booking: BookingCreate, db: Session = Depends(get_db)):
    """
    Create a new parking slot booking.
    
    Process:
    1. Check slot availability
    2. Lock the slot to prevent double booking (with fallback if Redis unavailable)
    3. Calculate booking amount based on duration
    4. Try to create Razorpay payment order
    5. Save booking (with Razorpay order if available, or cash payment flag)
    
    Args:
        booking: BookingCreate schema with slot_id, times, and user_id
        db: Database session (injected)
    
    Returns:
        booking_id and payment details (Razorpay order or cash payment info)
    
    Raises:
        HTTPException 400: If slot is not available or locked
    """
    # Check if slot is available
    slot = db.query(ParkingSlot).filter(ParkingSlot.id == booking.slot_id).first()
    if not slot or not slot.is_available:
        raise HTTPException(status_code=400, detail="Slot not available")

    # Try to lock the slot, but don't fail if Redis is unavailable
    try:
        if not lock_slot(booking.slot_id, booking.user_id):
            raise HTTPException(status_code=400, detail="Slot is currently locked")
    except Exception as e:
        print(f"Warning: Could not lock slot with Redis: {e}. Proceeding without lock.")

    # Calculate amount based on duration and hourly rate
    duration_hours = (booking.end_time - booking.start_time).total_seconds() / 3600
    amount = duration_hours * slot.price_per_hour

    # Try to create Razorpay order, fallback to cash payment if it fails
    order = None
    payment_method = "cash"
    razorpay_order_id = None
    
    try:
        order = create_razorpay_order(amount)
        payment_method = "razorpay"
        razorpay_order_id = order.get('id')
    except Exception as e:
        print(f"Razorpay order creation failed: {e} - Using cash payment fallback")
        payment_method = "cash"

    try:
        # Create booking record
        new_booking = Booking(
            user_id=booking.user_id,
            slot_id=booking.slot_id,
            start_time=booking.start_time,
            end_time=booking.end_time,
            razorpay_order_id=razorpay_order_id
        )
        db.add(new_booking)
        db.commit()
        db.refresh(new_booking)

        # Generate QR code data: BOOKING|booking_id|user_id|slot_id
        qr_code_data = f"BOOKING|{new_booking.id}|{booking.user_id}|{booking.slot_id}"
        new_booking.qr_code_data = qr_code_data
        db.add(new_booking)
        db.commit()

        # Mark slot as unavailable after booking is created
        slot.is_available = False
        db.add(slot)
        db.commit()

        response = {
            "booking_id": new_booking.id,
            "payment_method": payment_method,
            "amount": amount,
            "currency": "INR",
            "qr_code_data": qr_code_data
        }
        
        if order:
            response["order"] = order
        else:
            response["message"] = f"Booking confirmed! Please pay ₹{amount:.2f} at the parking counter"
        
        return response
    except Exception as e:
        print(f"Error creating booking: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating booking: {str(e)}")


@router.get("/user/{user_id}")
def get_user_bookings(user_id: int, db: Session = Depends(get_db)):
    """
    Get all bookings for a specific user.
    
    Args:
        user_id: The ID of the user
        db: Database session (injected)
    
    Returns:
        List of bookings with their details
    """
    bookings = db.query(Booking).filter(Booking.user_id == user_id).all()
    
    # Format response with additional details
    result = []
    for booking in bookings:
        slot = db.query(ParkingSlot).filter(ParkingSlot.id == booking.slot_id).first()
        result.append({
            "id": booking.id,
            "user_id": booking.user_id,
            "slot_id": booking.slot_id,
            "slot_number": slot.slot_number if slot else None,
            "start_time": booking.start_time.isoformat() if booking.start_time else None,
            "end_time": booking.end_time.isoformat() if booking.end_time else None,
            "status": booking.status,
            "payment_status": booking.payment_status,
            "razorpay_order_id": booking.razorpay_order_id,
            "razorpay_payment_id": booking.razorpay_payment_id,
            "qr_code_data": booking.qr_code_data,
            "price_per_hour": slot.price_per_hour if slot else None,
            "lot_name": slot.lot.name if slot and slot.lot else None,
            "created_at": booking.created_at.isoformat() if booking.created_at else None
        })
    
    return result
