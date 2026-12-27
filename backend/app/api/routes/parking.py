"""
Filename: parking.py
Purpose: Parking API routes - handles nearby parking lot discovery using Google Places API.
         Fetches real parking locations within a specified radius of user location.
Created by: Shubham Chaudhary
Created on: 25 February 2026
Last Updated on: 05 March 2026
"""

from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.parking_lot import ParkingLot
from app.models.parking_slot import ParkingSlot
from app.core.config import settings
import math
import requests

router = APIRouter()

# Google Places API endpoint
GOOGLE_PLACES_URL = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"


def calculate_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Calculate distance between two geographic points using Haversine formula.
    
    Args:
        lat1, lng1: Coordinates of first point (user location)
        lat2, lng2: Coordinates of second point (parking lot)
    
    Returns:
        Distance in kilometers
    """
    R = 6371  # Earth radius in km
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c


def get_dummy_parking_data(lat: float, lng: float, radius_km: float, db: Session) -> List[Dict[str, Any]]:
    """
    Fallback function - returns dummy parking data from database when Google API fails.
    
    Args:
        lat: User's latitude
        lng: User's longitude
        radius_km: Search radius in kilometers
        db: Database session
    
    Returns:
        List of parking lots from database as fallback data
    """
    # Get all parking lots from database
    lots = db.query(ParkingLot).all()
    
    results = []
    for lot in lots:
        # Calculate distance from user location
        dist = calculate_distance(lat, lng, lot.latitude, lot.longitude)
        
        # Only include if within radius
        if dist <= radius_km:
            # Get available slots count
            available_slots = db.query(ParkingSlot).filter(
                ParkingSlot.lot_id == lot.id,
                ParkingSlot.is_available == True
            ).count()
            
            results.append({
                "id": lot.id,
                "google_place_id": f"dummy_{lot.id}",
                "name": lot.name,
                "latitude": lot.latitude,
                "longitude": lot.longitude,
                "distance": round(dist, 2),
                "address": lot.address,
                "rating": 4.5,  # Dummy rating
                "total_ratings": 100,  # Dummy count
                "is_open": True,  # Assume open
                "total_slots": lot.total_slots,
                "available_slots": available_slots,
                "source": "database"  # Mark as fallback data
            })
    
    # Sort by distance
    results.sort(key=lambda x: x["distance"])
    return results


def fetch_google_parking_places(lat: float, lng: float, radius_km: float) -> List[Dict[str, Any]]:
    """
    Fetch parking places from Google Places API.
    
    Args:
        lat: User's latitude
        lng: User's longitude
        radius_km: Search radius in kilometers
    
    Returns:
        List of parking locations from Google Places API
    """
    radius_meters = int(radius_km * 1000)  # Convert km to meters
    
    params = {
        "location": f"{lat},{lng}",
        "radius": radius_meters,
        "type": "parking",
        "key": settings.google_maps_api_key
    }
    
    all_results = []
    
    try:
        # Initial request
        response = requests.get(GOOGLE_PLACES_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data.get("status") == "REQUEST_DENIED":
            print("Google API key is invalid or restricted - will use fallback data")
            return None  # Signal to use fallback
        
        if data.get("status") == "ZERO_RESULTS":
            return []
        
        all_results.extend(data.get("results", []))
        
        # Handle pagination (Google returns max 20 results per page, up to 60 total)
        next_page_token = data.get("next_page_token")
        page_count = 1
        
        while next_page_token and page_count < 3:  # Max 3 pages (60 results)
            import time
            time.sleep(2)  # Google requires a short delay before using next_page_token
            
            page_params = {
                "pagetoken": next_page_token,
                "key": settings.google_maps_api_key
            }
            
            response = requests.get(GOOGLE_PLACES_URL, params=page_params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            all_results.extend(data.get("results", []))
            next_page_token = data.get("next_page_token")
            page_count += 1
        
        return all_results
        
    except (requests.RequestException, Exception) as e:
        print(f"Google Places API error: {e} - will use fallback data")
        return None  # Signal to use fallback


@router.get("/nearby")
def get_nearby_parking(
    lat: float,
    lng: float,
    radius: Optional[float] = Query(10.0, description="Search radius in kilometers"),
    db: Session = Depends(get_db)
):
    """
    Retrieve parking lots - tries Google Places API first, falls back to database if API fails.
    
    Args:
        lat: User's latitude
        lng: User's longitude
        radius: Maximum distance in km (default: 10km)
    
    Returns:
        List of parking lots with name, location, distance, and address.
        If Google API fails, returns dummy data from database.
    """
    # Try to fetch from Google Places API
    google_places = fetch_google_parking_places(lat, lng, radius)
    
    # If Google API failed (returned None), use fallback database data
    if google_places is None:
        print(f"Using fallback database data for nearby parking")
        return get_dummy_parking_data(lat, lng, radius, db)
    
    # If Google API succeeded, process results
    results = []
    
    for idx, place in enumerate(google_places):
        place_location = place.get("geometry", {}).get("location", {})
        place_lat = place_location.get("lat", 0)
        place_lng = place_location.get("lng", 0)
        
        # Calculate actual distance
        dist = calculate_distance(lat, lng, place_lat, place_lng)
        
        # Only include if within radius (double-check)
        if dist <= radius:
            results.append({
                "id": idx + 1,  # Use index as ID since these are Google results
                "google_place_id": place.get("place_id"),
                "name": place.get("name", "Parking"),
                "latitude": place_lat,
                "longitude": place_lng,
                "distance": round(dist, 2),
                "address": place.get("vicinity", ""),
                "rating": place.get("rating"),
                "total_ratings": place.get("user_ratings_total", 0),
                "is_open": place.get("opening_hours", {}).get("open_now"),
                "total_slots": None,  # Google doesn't provide this
                "available_slots": None,  # Google doesn't provide this
                "source": "google"  # Mark as Google data
            })
    
    # Sort by distance
    results.sort(key=lambda x: x["distance"])
    
    return results


@router.get("/lots/{lot_id}/slots")
def get_parking_slots(lot_id: int, db: Session = Depends(get_db)):
    """
    Get all slots for a specific parking lot.
    """
    slots = db.query(ParkingSlot).filter(ParkingSlot.lot_id == lot_id).all()
    return [
        {
            "id": slot.id,
            "slot_number": slot.slot_number,
            "is_available": slot.is_available,
            "price_per_hour": slot.price_per_hour,
        }
        for slot in slots
    ]
