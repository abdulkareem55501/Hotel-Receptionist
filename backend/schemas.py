"""
Pydantic Models for API Request/Response Validation

Validates all incoming requests and outgoing responses.

Benefits:
- Type safety
- Automatic validation
- OpenAPI documentation
- Serialization/deserialization
"""

from pydantic import BaseModel, Field, EmailStr, validator
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


# ============================================================================
# ENUMS
# ============================================================================

class RoomTypeEnum(str, Enum):
    """Room types."""
    STANDARD = "Standard"
    DELUXE = "Deluxe"
    SUITE = "Suite"
    PRESIDENTIAL = "Presidential"


class BookingStatusEnum(str, Enum):
    """Booking status values."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked_in"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class FAQCategoryEnum(str, Enum):
    """FAQ categories."""
    CHECKIN = "checkin"
    CHECKOUT = "checkout"
    DINING = "dining"
    AMENITIES = "amenities"
    POLICIES = "policies"
    ACCESSIBILITY = "accessibility"
    SERVICES = "services"
    SUPPORT = "support"
    TECHNICAL = "technical"
    BOOKING = "booking"


# ============================================================================
# REQUEST MODELS
# ============================================================================

class ChatRequestSchema(BaseModel):
    """Request model for /api/chat endpoint."""
    session_id: Optional[str] = Field(
        None,
        description="Session ID (auto-generated if not provided)"
    )
    message: str = Field(
        ...,
        description="User message",
        min_length=1,
        max_length=5000
    )

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "550e8400-e29b-41d4-a716-446655440000",
                "message": "I'd like to book a room for July 15-20"
            }
        }


class SessionInitializeSchema(BaseModel):
    """Request model for /api/session endpoint."""
    pass  # No required fields


class AvailabilityCheckSchema(BaseModel):
    """Request model for /api/availability endpoint."""
    check_in: str = Field(
        ...,
        description="Check-in date (YYYY-MM-DD)",
        pattern=r"^\d{4}-\d{2}-\d{2}$"
    )
    check_out: str = Field(
        ...,
        description="Check-out date (YYYY-MM-DD)",
        pattern=r"^\d{4}-\d{2}-\d{2}$"
    )
    room_type: Optional[RoomTypeEnum] = Field(None, description="Room type filter")
    max_price: Optional[float] = Field(None, description="Maximum price per night", ge=0)

    @validator("check_out")
    def validate_dates(cls, v, values):
        if "check_in" in values and v <= values["check_in"]:
            raise ValueError("check_out must be after check_in")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "check_in": "2026-07-15",
                "check_out": "2026-07-20",
                "room_type": "Deluxe",
                "max_price": 250.0
            }
        }


class BookingCreateSchema(BaseModel):
    """Request model for creating a booking."""
    guest_name: str = Field(..., description="Guest full name", min_length=1, max_length=255)
    guest_email: EmailStr = Field(..., description="Guest email address")
    guest_phone: Optional[str] = Field(None, description="Guest phone number", max_length=20)
    room_id: int = Field(..., description="Room ID to book", gt=0)
    check_in_date: str = Field(
        ...,
        description="Check-in date (YYYY-MM-DD)",
        pattern=r"^\d{4}-\d{2}-\d{2}$"
    )
    check_out_date: str = Field(
        ...,
        description="Check-out date (YYYY-MM-DD)",
        pattern=r"^\d{4}-\d{2}-\d{2}$"
    )
    number_of_guests: int = Field(..., description="Number of guests", gt=0)
    notes: Optional[str] = Field(None, description="Special requests", max_length=1000)

    @validator("check_out_date")
    def validate_booking_dates(cls, v, values):
        if "check_in_date" in values and v <= values["check_in_date"]:
            raise ValueError("check_out_date must be after check_in_date")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "guest_name": "John Doe",
                "guest_email": "john@example.com",
                "guest_phone": "+1-555-0123",
                "room_id": 1,
                "check_in_date": "2026-07-15",
                "check_out_date": "2026-07-20",
                "number_of_guests": 2,
                "notes": "High floor preferred, ocean view"
            }
        }


class BookingModifySchema(BaseModel):
    """Request model for modifying a booking."""
    booking_id: int = Field(..., description="Booking ID", gt=0)
    check_in_date: Optional[str] = Field(
        None,
        description="New check-in date (YYYY-MM-DD)",
        pattern=r"^\d{4}-\d{2}-\d{2}$"
    )
    check_out_date: Optional[str] = Field(
        None,
        description="New check-out date (YYYY-MM-DD)",
        pattern=r"^\d{4}-\d{2}-\d{2}$"
    )
    room_id: Optional[int] = Field(None, description="New room ID", gt=0)
    notes: Optional[str] = Field(None, description="Updated notes", max_length=1000)

    class Config:
        json_schema_extra = {
            "example": {
                "booking_id": 1,
                "check_out_date": "2026-07-21",
                "notes": "Extended stay - need high floor"
            }
        }


class BookingCancelSchema(BaseModel):
    """Request model for cancelling a booking."""
    booking_id: int = Field(..., description="Booking ID to cancel", gt=0)

    class Config:
        json_schema_extra = {
            "example": {"booking_id": 1}
        }


class FAQSearchSchema(BaseModel):
    """Request model for FAQ search."""
    query: str = Field(
        ...,
        description="Search query",
        min_length=1,
        max_length=500
    )
    category: Optional[FAQCategoryEnum] = Field(None, description="Filter by category")
    top_k: int = Field(3, description="Number of results", ge=1, le=10)

    class Config:
        json_schema_extra = {
            "example": {
                "query": "What time is check-in?",
                "category": "checkin",
                "top_k": 3
            }
        }


class RoomRecommendSchema(BaseModel):
    """Request model for room recommendations."""
    budget_min: Optional[float] = Field(None, description="Minimum budget per night", ge=0)
    budget_max: Optional[float] = Field(None, description="Maximum budget per night", ge=0)
    party_size: Optional[int] = Field(None, description="Number of guests", ge=1)
    preferred_view: Optional[str] = Field(None, description="Preferred view type")
    prefer_quiet: bool = Field(False, description="Prefer quiet location")
    require_accessible: bool = Field(False, description="Require accessibility")
    check_in_date: Optional[str] = Field(None, description="Check-in date for availability", pattern=r"^\d{4}-\d{2}-\d{2}$")
    check_out_date: Optional[str] = Field(None, description="Check-out date for availability", pattern=r"^\d{4}-\d{2}-\d{2}$")

    @validator("budget_max")
    def validate_budget(cls, v, values):
        if v is not None and "budget_min" in values and values["budget_min"] is not None:
            if v < values["budget_min"]:
                raise ValueError("budget_max must be >= budget_min")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "budget_min": 150,
                "budget_max": 250,
                "party_size": 2,
                "preferred_view": "Ocean",
                "prefer_quiet": True,
                "check_in_date": "2026-07-15",
                "check_out_date": "2026-07-20"
            }
        }


# ============================================================================
# RESPONSE MODELS
# ============================================================================

class MessageSchema(BaseModel):
    """Single message in conversation."""
    role: str = Field(..., description="'guest' or 'agent'")
    content: str = Field(..., description="Message text")
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class RoomSchema(BaseModel):
    """Room information."""
    room_id: int
    room_number: str
    floor: int
    room_type: str
    price_per_night: float
    capacity: int
    view: str
    amenities: List[str]
    is_accessible: bool
    smoking_allowed: bool
    description: Optional[str] = None


class BookingSchema(BaseModel):
    """Booking information."""
    booking_id: int
    confirmation_code: str
    guest_name: str
    guest_email: str
    room_number: str
    room_type: str
    check_in_date: str
    check_out_date: str
    number_of_guests: int
    total_price: float
    status: str


class FAQSchema(BaseModel):
    """FAQ result."""
    faq_id: int
    question: str
    answer: str
    category: str
    relevance_score: float
    relevance_percentage: float


class RoomRecommendationSchema(BaseModel):
    """Room recommendation."""
    rank: int
    room_id: int
    room_number: str
    room_type: str
    price_per_night: float
    capacity: int
    view: str
    floor: int
    is_accessible: bool
    amenities: List[str]
    score: float
    score_percentage: float
    why_recommended: List[str]
    description: Optional[str] = None


class ChatResponseSchema(BaseModel):
    """Response from /api/chat endpoint."""
    session_id: str
    response: str
    tool_calls: List[Dict[str, Any]] = Field(default_factory=list)
    memory_state: Optional[Dict[str, Any]] = None
    timestamp: str

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "550e8400-e29b-41d4-a716-446655440000",
                "response": "Great! I found 3 available rooms for your dates...",
                "tool_calls": [
                    {"name": "check_availability"},
                    {"name": "recommend_room"}
                ],
                "timestamp": "2026-07-09T15:30:45.123456"
            }
        }


class AvailabilityResponseSchema(BaseModel):
    """Response from availability check."""
    success: bool
    available_rooms: List[RoomSchema] = Field(default_factory=list)
    total_available: int
    check_in_date: str
    check_out_date: str
    number_of_nights: int
    filters_applied: Dict[str, Any]
    error: Optional[str] = None


class BookingResponseSchema(BaseModel):
    """Response from booking operations."""
    success: bool
    action: str
    booking_id: Optional[int] = None
    confirmation_code: Optional[str] = None
    message: Optional[str] = None
    error: Optional[str] = None
    booking_details: Optional[BookingSchema] = None


class FAQSearchResponseSchema(BaseModel):
    """Response from FAQ search."""
    success: bool
    faqs: List[FAQSchema] = Field(default_factory=list)
    count: int
    query: str
    category_filter: Optional[str] = None
    error: Optional[str] = None


class RecommendationResponseSchema(BaseModel):
    """Response from room recommendations."""
    success: bool
    recommendations: List[RoomRecommendationSchema] = Field(default_factory=list)
    count: int
    preferences_considered: Dict[str, Any]
    error: Optional[str] = None


class SessionResponseSchema(BaseModel):
    """Response from session initialization."""
    session_id: str
    hotel_name: str
    welcome_message: str


class HealthResponseSchema(BaseModel):
    """Response from health check."""
    status: str
    hotel: str
    environment: str
    version: str = "1.0.0"


class ConversationHistorySchema(BaseModel):
    """Conversation history response."""
    session_id: str
    guest_name: Optional[str] = None
    messages: List[Dict[str, Any]]
    message_count: int
    current_state: str


class HotelInfoSchema(BaseModel):
    """Hotel information."""
    name: str
    location: str
    phone: str
    email: str
    amenities: List[str]


class ErrorResponseSchema(BaseModel):
    """Error response."""
    error: str
    detail: Optional[str] = None
    status_code: Optional[int] = None


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def validate_email(email: str) -> bool:
    """Validate email format."""
    try:
        EmailStr.validate(email)
        return True
    except Exception:
        return False


def validate_date_format(date_str: str) -> bool:
    """Validate YYYY-MM-DD date format."""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False
