"""
Availability Checker Tool

Checks room availability for specified dates and criteria.

Key Features:
- Validates check-in/check-out dates
- Finds available rooms (no conflicts)
- Filters by room type, capacity, price
- Returns detailed room information
- Never hallucInates availability

Business Rules:
- check_out_date MUST be > check_in_date
- Can only book rooms with no overlapping bookings
- Only confirmed/checked-in bookings block availability
- Pending bookings do NOT block availability
"""

import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from database import get_session
from models import Room, Booking, BookingStatus

logger = logging.getLogger(__name__)


async def check_availability(
    check_in_date: str,
    check_out_date: str,
    room_type: Optional[str] = None,
    capacity: Optional[int] = None,
    max_price: Optional[float] = None
) -> Dict[str, Any]:
    """
    Check room availability for specified dates and criteria.

    Args:
        check_in_date: Check-in date (YYYY-MM-DD)
        check_out_date: Check-out date (YYYY-MM-DD)
        room_type: Optional room type filter (Standard/Deluxe/Suite/Presidential)
        capacity: Optional minimum guest capacity
        max_price: Optional maximum price per night

    Returns:
        Dictionary with:
        - success: True if query succeeded
        - available_rooms: List of available rooms with details
        - total_available: Count of available rooms
        - requested_dates: Echo back requested dates
        - error: Error message if applicable
    """
    logger.info(f"🔍 Checking availability: {check_in_date} to {check_out_date}")

    db = get_session()
    try:
        # Validate and parse dates
        try:
            check_in = datetime.strptime(check_in_date, "%Y-%m-%d")
            check_out = datetime.strptime(check_out_date, "%Y-%m-%d")
        except ValueError as e:
            logger.error(f"❌ Invalid date format: {e}")
            return {
                "success": False,
                "error": f"Invalid date format. Use YYYY-MM-DD. Error: {str(e)}"
            }

        # Validate date logic
        if check_out <= check_in:
            logger.error("❌ Check-out must be after check-in")
            return {
                "success": False,
                "error": "Check-out date must be after check-in date"
            }

        # Build base query
        query = db.query(Room)

        # Apply filters
        if room_type:
            query = query.filter(Room.room_type == room_type)
            logger.info(f"   Filtering by room type: {room_type}")

        if capacity:
            query = query.filter(Room.capacity >= capacity)
            logger.info(f"   Filtering by capacity: >= {capacity}")

        if max_price:
            query = query.filter(Room.price_per_night <= max_price)
            logger.info(f"   Filtering by price: <= ${max_price}/night")

        all_filtered_rooms = query.all()
        logger.info(f"   Found {len(all_filtered_rooms)} rooms matching criteria")

        # Check each room for conflicts
        available_rooms = []
        for room in all_filtered_rooms:
            # Find conflicting bookings
            # A booking conflicts if:
            # - Status is CONFIRMED or CHECKED_IN
            # - Booking overlaps our dates
            conflicts = db.query(Booking).filter(
                and_(
                    Booking.room_id == room.id,
                    Booking.status.in_([
                        BookingStatus.CONFIRMED.value,
                        BookingStatus.CHECKED_IN.value
                    ]),
                    # Date overlap check: NOT (our_checkout <= their_checkin OR our_checkin >= their_checkout)
                    or_(
                        and_(check_out > Booking.check_in_date, check_in < Booking.check_out_date)
                    )
                )
            ).all()

            if not conflicts:
                # Room is available!
                available_rooms.append({
                    "room_id": room.id,
                    "room_number": room.room_number,
                    "floor": room.floor,
                    "room_type": room.room_type,
                    "price_per_night": room.price_per_night,
                    "capacity": room.capacity,
                    "view": room.view,
                    "amenities": room.amenities.split(","),
                    "is_accessible": room.is_accessible,
                    "smoking_allowed": room.smoking_allowed,
                    "description": room.description
                })

        # Calculate number of nights
        num_nights = (check_out - check_in).days

        logger.info(f"✅ Found {len(available_rooms)} available rooms")

        return {
            "success": True,
            "available_rooms": available_rooms,
            "total_available": len(available_rooms),
            "check_in_date": check_in_date,
            "check_out_date": check_out_date,
            "number_of_nights": num_nights,
            "filters_applied": {
                "room_type": room_type,
                "min_capacity": capacity,
                "max_price": max_price
            }
        }

    except Exception as e:
        logger.error(f"❌ Availability check failed: {str(e)}")
        return {
            "success": False,
            "error": f"Database error: {str(e)}"
        }

    finally:
        db.close()
