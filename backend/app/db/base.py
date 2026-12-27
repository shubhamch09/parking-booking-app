"""
Filename: base.py
Purpose: SQLAlchemy declarative base class - all database models inherit from this Base class.
         This enables SQLAlchemy ORM to map Python classes to database tables.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 28 February 2026
"""

from sqlalchemy.ext.declarative import declarative_base

# Base class for all database models
# All model classes (User, ParkingLot, Booking, etc.) inherit from this
Base = declarative_base()
