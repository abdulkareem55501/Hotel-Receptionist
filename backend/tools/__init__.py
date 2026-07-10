"""
MCP Tools package for AI Hotel Receptionist.

Contains implementations of all 6 MCP tools:
- availability: Check room availability
- booking: Manage bookings
- faq: Semantic FAQ search
- preferences: Room recommendations
- email: Send notifications
- weather: Weather information

Each tool:
- Validates inputs
- Queries database (via SQLAlchemy)
- Returns structured responses
- Handles errors gracefully
"""

from .availability import check_availability
from .booking import manage_booking
from .faq import search_faq
from .preferences import recommend_room
from .email import send_email
from .weather import get_weather

__all__ = [
    "check_availability",
    "manage_booking",
    "search_faq",
    "recommend_room",
    "send_email",
    "get_weather",
]
