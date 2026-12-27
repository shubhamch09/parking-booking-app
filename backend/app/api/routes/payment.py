"""
Filename: payment.py
Purpose: Payment API routes - handles Razorpay payment verification.
         Updates booking status after successful payment.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 28 February 2026
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db.session import get_db
from app.models.booking import Booking
from app.services.booking_service import unlock_slot
from app.services.payment_service import verify_payment as verify_razorpay_payment

router = APIRouter()


class PaymentVerify(BaseModel):
    """Request schema for payment verification"""
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


@router.post("/verify")
def verify_payment(payment: PaymentVerify, db: Session = Depends(get_db)):
    """
    Verify Razorpay payment and update booking status.
    
    Process:
    1. Verify payment signature with Razorpay
    2. If failed, unlock the slot and raise error
    3. If successful, update booking payment status
    
    Args:
        payment: PaymentVerify schema with Razorpay details
        db: Database session (injected)
    
    Returns:
        Success status and booking_id
    
    Raises:
        HTTPException 400: If payment verification fails
    """
    # Verify payment with Razorpay
    if not verify_razorpay_payment(
        payment.razorpay_order_id,
        payment.razorpay_payment_id,
        payment.razorpay_signature
    ):
        # Payment failed - unlock the slot for other users
        booking = db.query(Booking).filter(
            Booking.razorpay_order_id == payment.razorpay_order_id
        ).first()
        if booking:
            unlock_slot(booking.slot_id)
        raise HTTPException(status_code=400, detail="Payment verification failed")

    # Update booking with completed payment status
    booking = db.query(Booking).filter(
        Booking.razorpay_order_id == payment.razorpay_order_id
    ).first()
    if booking:
        booking.payment_status = "COMPLETED"
        booking.razorpay_payment_id = payment.razorpay_payment_id
        db.commit()

    return {"status": "success", "booking_id": booking.id if booking else None}
