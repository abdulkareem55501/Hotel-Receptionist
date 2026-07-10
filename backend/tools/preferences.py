"""
Room Preference Recommender Tool

Recommends rooms based on guest preferences and budget.

Key Features:
- Scores rooms based on multiple criteria
- Explains WHY each room is recommended
- Considers budget, view, capacity, accessibility
- Checks availability if dates provided
- Returns top recommendations with reasoning

Algorithm:
1. Filter by hard constraints (budget, capacity, accessibility)
2. Score by preferences (view type, quiet floors, etc.)
3. Sort by combined score
4. Return top recommendations with explanations

Important: ALWAYS explain recommendations
"""

import logging
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_

from database import get_session
from models import Room, Booking, BookingStatus
from datetime import datetime

logger = logging.getLogger(__name__)

# Room scoring weights
WEIGHTS = {
    "budget_match": 0.25,      # Price alignment
    "view_match": 0.20,         # Preferred view
    "floor_quiet": 0.15,        # Higher floors = quieter
    "capacity_fit": 0.20,       # Room size fit
    "amenities": 0.10,          # Amenities score
    "accessibility": 0.10       # Accessibility match
}


def _score_room(
    room: Room,
    budget_min: Optional[float] = None,
    budget_max: Optional[float] = None,
    party_size: Optional[int] = None,
    preferred_view: Optional[str] = None,
    prefer_quiet: bool = False,
    require_accessible: bool = False
) -> tuple[float, List[str]]:
    """
    Score a room based on preferences.

    Returns:
        (total_score, reasoning_list)
    """
    scores = {}
    reasoning = []

    # Budget match (0-1)
    if budget_min and budget_max:
        if room.price_per_night < budget_min:
            scores["budget_match"] = 0.8  # Below budget
            reasoning.append("✅ Below your budget")
        elif room.price_per_night <= budget_max:
            # Perfect fit
            budget_range = budget_max - budget_min
            budget_pos = (room.price_per_night - budget_min) / budget_range if budget_range > 0 else 0.5
            # Score closer to middle as 1.0, edges as lower
            scores["budget_match"] = 1.0 - abs(budget_pos - 0.5) * 0.4
            reasoning.append(f"💰 ${room.price_per_night:.0f}/night (within budget)")
        else:
            scores["budget_match"] = 0.3  # Above budget
            reasoning.append(f"⚠️  ${room.price_per_night:.0f}/night (above max)")
    else:
        scores["budget_match"] = 0.5

    # View preference match
    if preferred_view:
        if preferred_view.lower() in room.view.lower():
            scores["view_match"] = 1.0
            reasoning.append(f"🌅 {room.view} view (your preference)")
        else:
            scores["view_match"] = 0.4
    else:
        scores["view_match"] = 0.5

    # Floor quietness (higher floors = quieter, assume)
    if prefer_quiet:
        # Scale: floor 1 = 0.2, floor 6 = 1.0
        scores["floor_quiet"] = min(1.0, room.floor / 6.0)
        if room.floor >= 4:
            reasoning.append(f"🤫 Floor {room.floor} (quiet location)")
        else:
            reasoning.append(f"Floor {room.floor}")
    else:
        scores["floor_quiet"] = 0.5

    # Capacity fit (score higher if room fits size exactly, not too big/small)
    if party_size:
        if room.capacity >= party_size:
            # Capacity fits
            scores["capacity_fit"] = 1.0 - (room.capacity - party_size) * 0.1
            scores["capacity_fit"] = max(0.5, scores["capacity_fit"])
            reasoning.append(f"👥 Capacity {room.capacity} ({party_size} guests)")
        else:
            scores["capacity_fit"] = 0.1  # Too small
    else:
        scores["capacity_fit"] = 0.5

    # Amenities score (higher scores for more amenities)
    amenity_count = len(room.amenities.split(",")) if room.amenities else 0
    scores["amenities"] = min(1.0, amenity_count / 10.0)

    # Accessibility
    if require_accessible:
        scores["accessibility"] = 1.0 if room.is_accessible else 0.0
        if room.is_accessible:
            reasoning.append("♿ Wheelchair accessible")
        else:
            reasoning.append("❌ Not accessible (won't recommend)")
    else:
        scores["accessibility"] = 0.5

    # Compute weighted total
    total_score = sum(scores.get(k, 0) * v for k, v in WEIGHTS.items())

    # If hard constraint failed, kill score
    if require_accessible and not room.is_accessible:
        total_score = 0.0

    return total_score, reasoning


async def recommend_room(
    budget_min: Optional[float] = None,
    budget_max: Optional[float] = None,
    party_size: Optional[int] = None,
    preferred_view: Optional[str] = None,
    prefer_quiet: bool = False,
    require_accessible: bool = False,
    check_in_date: Optional[str] = None,
    check_out_date: Optional[str] = None
) -> Dict[str, Any]:
    """
    Recommend rooms based on guest preferences.

    Args:
        budget_min: Minimum budget per night
        budget_max: Maximum budget per night
        party_size: Number of guests
        preferred_view: Preferred view (Ocean/City/Garden/etc.)
        prefer_quiet: Prefer quiet room/floor
        require_accessible: Require wheelchair accessible
        check_in_date: Check-in date (optional, for availability check)
        check_out_date: Check-out date (optional, for availability check)

    Returns:
        Dictionary with:
        - success: True if recommendations found
        - recommendations: List of rooms with scores and explanations
        - count: Number of recommendations
        - error: Error message if applicable
    """
    logger.info("🏨 Generating room recommendations")

    db = get_session()
    try:
        # Get all rooms
        all_rooms = db.query(Room).all()
        logger.info(f"   Evaluating {len(all_rooms)} rooms")

        if not all_rooms:
            return {
                "success": True,
                "recommendations": [],
                "count": 0,
                "message": "No rooms available"
            }

        # Parse dates if provided
        available_room_ids = None
        if check_in_date and check_out_date:
            try:
                check_in = datetime.strptime(check_in_date, "%Y-%m-%d")
                check_out = datetime.strptime(check_out_date, "%Y-%m-%d")
                logger.info(f"   Checking availability for {check_in_date} to {check_out_date}")

                # Find available rooms
                conflicts = db.query(Booking.room_id).filter(
                    and_(
                        Booking.status.in_([
                            BookingStatus.CONFIRMED.value,
                            BookingStatus.CHECKED_IN.value
                        ]),
                        and_(check_out > Booking.check_in_date, check_in < Booking.check_out_date)
                    )
                ).distinct().all()

                conflict_room_ids = {row[0] for row in conflicts}
                available_room_ids = {room.id for room in all_rooms if room.id not in conflict_room_ids}
                logger.info(f"   {len(available_room_ids)} rooms available for dates")

            except ValueError as e:
                logger.error(f"❌ Date parsing error: {e}")
                return {"success": False, "error": f"Invalid date format: {e}"}

        # Score all rooms
        room_scores = []
        for room in all_rooms:
            # Skip if not available (if dates provided)
            if available_room_ids and room.id not in available_room_ids:
                continue

            score, reasoning = _score_room(
                room,
                budget_min=budget_min,
                budget_max=budget_max,
                party_size=party_size,
                preferred_view=preferred_view,
                prefer_quiet=prefer_quiet,
                require_accessible=require_accessible
            )

            room_scores.append((room, score, reasoning))

        # Sort by score (descending)
        room_scores.sort(key=lambda x: x[1], reverse=True)
        logger.info(f"   Scored and sorted {len(room_scores)} rooms")

        # Get top 3 recommendations
        top_count = min(3, len(room_scores))
        top_rooms = room_scores[:top_count]

        # Format results
        recommendations = []
        for rank, (room, score, reasoning) in enumerate(top_rooms, 1):
            recommendations.append({
                "rank": rank,
                "room_id": room.id,
                "room_number": room.room_number,
                "room_type": room.room_type,
                "price_per_night": room.price_per_night,
                "capacity": room.capacity,
                "view": room.view,
                "floor": room.floor,
                "is_accessible": room.is_accessible,
                "amenities": room.amenities.split(","),
                "score": round(score, 2),
                "score_percentage": round(score * 100, 0),
                "why_recommended": reasoning,
                "description": room.description
            })

        logger.info(f"✅ Generated {len(recommendations)} recommendations")

        return {
            "success": True,
            "recommendations": recommendations,
            "count": len(recommendations),
            "preferences_considered": {
                "budget_range": f"${budget_min}-${budget_max}" if budget_min and budget_max else "Any",
                "party_size": party_size or "Any",
                "preferred_view": preferred_view or "Any",
                "quiet_preference": prefer_quiet,
                "accessibility_required": require_accessible
            }
        }

    except Exception as e:
        logger.error(f"❌ Recommendation failed: {str(e)}")
        return {
            "success": False,
            "error": f"Error generating recommendations: {str(e)}"
        }

    finally:
        db.close()
