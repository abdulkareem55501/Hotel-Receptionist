"""
SQLAlchemy ORM models for AI Hotel Receptionist database.

Defines all tables and relationships:
- Room: Hotel rooms with types, pricing, amenities
- Booking: Guest reservations with date management
- Guest: Guest profiles and contact information
- FAQ: Hotel FAQs for semantic search
- RoomPreference: Guest preferences for room recommendations

Design Principle: No business logic in models - models only define schema.
All validation happens in tools or schemas.
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime,
    Boolean, ForeignKey, Enum, Text, Index, CheckConstraint
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import enum

Base = declarative_base()


class RoomType(str, enum.Enum):
    """Hotel room types."""
    STANDARD = "Standard"
    DELUXE = "Deluxe"
    SUITE = "Suite"
    PRESIDENTIAL = "Presidential"


class BookingStatus(str, enum.Enum):
    """Booking lifecycle states."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked_in"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Room(Base):
    """
    Hotel room entity.

    Attributes:
        id: Unique room identifier
        room_number: Physical room number (e.g., 201, 304)
        floor: Floor number (for elevator/navigation)
        room_type: Room classification (Standard/Deluxe/Suite/Presidential)
        price_per_night: Nightly rate in USD
        capacity: Maximum guests
        amenities: JSON-like string of amenities (wifi, ac, tv, etc.)
        view: Room view type (city/ocean/garden/courtyard)
        is_accessible: Wheelchair accessible
        smoking_allowed: Smoking policy
        description: Detailed room description for recommendations
        created_at: Record creation timestamp
        updated_at: Last modification timestamp
        bookings: Relationship to Booking table
    """
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String(10), unique=True, nullable=False, index=True)
    floor = Column(Integer, nullable=False)
    room_type = Column(String(50), nullable=False, index=True)
    price_per_night = Column(Float, nullable=False)
    capacity = Column(Integer, nullable=False)
    amenities = Column(Text, nullable=False)  # e.g., "WiFi,AC,TV,Mini-bar,Safe"
    view = Column(String(50), nullable=False)  # e.g., "Ocean", "City", "Garden"
    is_accessible = Column(Boolean, default=False)
    smoking_allowed = Column(Boolean, default=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    bookings = relationship("Booking", back_populates="room", cascade="all, delete-orphan")

    # Constraints
    __table_args__ = (
        CheckConstraint("price_per_night > 0", name="positive_price"),
        CheckConstraint("capacity > 0", name="positive_capacity"),
        CheckConstraint("floor >= 1", name="valid_floor"),
        Index("idx_room_type_price", "room_type", "price_per_night"),
        Index("idx_capacity_price", "capacity", "price_per_night"),
    )

    def __repr__(self) -> str:
        return f"<Room(number={self.room_number}, type={self.room_type}, price=${self.price_per_night})>"


class Guest(Base):
    """
    Guest profile entity.

    Attributes:
        id: Unique guest identifier
        name: Guest full name
        email: Email address (unique per guest)
        phone: Phone number
        preferences: Guest preferences (stored as JSON string in Phase 2)
        total_bookings: Count of bookings (denormalized for stats)
        created_at: Record creation timestamp
        updated_at: Last modification timestamp
        bookings: Relationship to Booking table
    """
    __tablename__ = "guests"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(20), nullable=True)
    preferences = Column(Text, nullable=True)  # JSON string: budget, view, quiet, etc.
    total_bookings = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    bookings = relationship("Booking", back_populates="guest", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Guest(name={self.name}, email={self.email})>"


class Booking(Base):
    """
    Guest booking (reservation) entity.

    Attributes:
        id: Unique booking identifier
        guest_id: Reference to Guest (foreign key)
        room_id: Reference to Room (foreign key)
        check_in_date: Arrival date (YYYY-MM-DD)
        check_out_date: Departure date (YYYY-MM-DD)
        number_of_guests: Guest count for this booking
        status: Booking state (pending/confirmed/checked_in/completed/cancelled)
        confirmation_code: Unique confirmation code (6-char alphanumeric)
        total_price: Total booking price (nights * room.price_per_night)
        notes: Special requests, accessibility needs, etc.
        created_at: Booking creation timestamp
        updated_at: Last modification timestamp
        guest: Relationship to Guest
        room: Relationship to Room
    """
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    guest_id = Column(Integer, ForeignKey("guests.id"), nullable=False, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False, index=True)
    check_in_date = Column(DateTime, nullable=False, index=True)
    check_out_date = Column(DateTime, nullable=False, index=True)
    number_of_guests = Column(Integer, nullable=False)
    status = Column(String(50), default=BookingStatus.PENDING.value, index=True)
    confirmation_code = Column(String(10), unique=True, nullable=False, index=True)
    total_price = Column(Float, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    guest = relationship("Guest", back_populates="bookings")
    room = relationship("Room", back_populates="bookings")

    # Constraints
    __table_args__ = (
        CheckConstraint("check_out_date > check_in_date", name="valid_dates"),
        CheckConstraint("number_of_guests > 0", name="positive_guests"),
        CheckConstraint("total_price > 0", name="positive_total_price"),
        Index("idx_guest_dates", "guest_id", "check_in_date", "check_out_date"),
        Index("idx_room_dates", "room_id", "check_in_date", "check_out_date"),
        Index("idx_confirmation_code", "confirmation_code"),
    )

    def __repr__(self) -> str:
        return f"<Booking(id={self.id}, guest_id={self.guest_id}, room_id={self.room_id}, status={self.status})>"


class FAQ(Base):
    """
    Hotel FAQ entity for semantic search.

    Attributes:
        id: Unique FAQ identifier
        question: FAQ question text
        answer: FAQ answer text
        category: FAQ category (checkin/checkout/amenities/policies/etc.)
        embedding: Vector embedding for semantic search (stored as JSON string)
        created_at: Record creation timestamp
        updated_at: Last modification timestamp

    Note: embedding is populated by RAG pipeline (Sentence Transformers + ChromaDB)
    """
    __tablename__ = "faqs"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(String(500), nullable=False, unique=True, index=True)
    answer = Column(Text, nullable=False)
    category = Column(String(50), nullable=False, index=True)
    embedding = Column(Text, nullable=True)  # JSON string of vector embeddings
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index("idx_category", "category"),
    )

    def __repr__(self) -> str:
        return f"<FAQ(id={self.id}, question={self.question[:50]}...)>"


class RoomPreference(Base):
    """
    Room preference recommendation criteria.

    Used to store and retrieve guest preferences for room recommendations.
    This allows the agent to recommend rooms that match guest preferences.

    Attributes:
        id: Unique preference identifier
        guest_id: Reference to Guest (optional, null for general preferences)
        budget_min: Minimum price per night (in USD)
        budget_max: Maximum price per night (in USD)
        preferred_view: Preferred room view (ocean/city/garden/courtyard)
        party_size: Number of guests
        prefer_quiet: Preference for quiet rooms
        require_accessible: Accessibility requirement
        smoking_preference: Smoking allowed preference
        preferred_floor: Preferred floor (if specified)
        created_at: Record creation timestamp
    """
    __tablename__ = "room_preferences"

    id = Column(Integer, primary_key=True, index=True)
    guest_id = Column(Integer, ForeignKey("guests.id"), nullable=True, index=True)
    budget_min = Column(Float, nullable=False, default=50.0)
    budget_max = Column(Float, nullable=False, default=500.0)
    preferred_view = Column(String(50), nullable=True)
    party_size = Column(Integer, nullable=False, default=1)
    prefer_quiet = Column(Boolean, default=False)
    require_accessible = Column(Boolean, default=False)
    smoking_preference = Column(Boolean, default=False)
    preferred_floor = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Constraints
    __table_args__ = (
        CheckConstraint("budget_min > 0 AND budget_max > 0", name="positive_budget"),
        CheckConstraint("budget_max >= budget_min", name="valid_budget_range"),
        CheckConstraint("party_size > 0", name="positive_party_size"),
    )

    def __repr__(self) -> str:
        return f"<RoomPreference(guest_id={self.guest_id}, budget=${self.budget_min}-${self.budget_max})>"
