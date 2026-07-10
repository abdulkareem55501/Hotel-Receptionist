"""
Conversation Memory State Models

Defines Pydantic models for LangGraph memory state.

Architecture:
- ConversationMessage: Individual message (role, content)
- GuestPreferences: Guest preferences for recommendations
- BookingState: Current booking being discussed
- ConversationMemory: Complete conversation state

All models are Pydantic v2 compatible and serializable for persistence.
"""

from pydantic import BaseModel, Field, EmailStr, validator
from typing import List, Dict, Any, Optional
from datetime import datetime


class ConversationMessage(BaseModel):
    """Single message in conversation history."""
    role: str = Field(..., description="'guest' or 'agent'")
    content: str = Field(..., description="Message text")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}

    @validator("role")
    def validate_role(cls, v):
        if v not in ["guest", "agent"]:
            raise ValueError("role must be 'guest' or 'agent'")
        return v


class GuestPreferences(BaseModel):
    """Guest preferences for room recommendations."""
    budget_min: Optional[float] = Field(None, description="Minimum budget per night")
    budget_max: Optional[float] = Field(None, description="Maximum budget per night")
    party_size: Optional[int] = Field(None, description="Number of guests")
    preferred_view: Optional[str] = Field(None, description="Preferred view type")
    prefer_quiet: bool = Field(False, description="Prefer quiet room/floor")
    require_accessible: bool = Field(False, description="Require wheelchair accessible")
    smoking_preference: bool = Field(False, description="Allow smoking")

    class Config:
        json_encoders = {float: lambda v: round(v, 2)}


class BookingState(BaseModel):
    """Current booking being discussed."""
    booking_id: Optional[int] = Field(None, description="Booking ID if exists")
    confirmation_code: Optional[str] = Field(None, description="Confirmation code")
    room_id: Optional[int] = Field(None, description="Selected room ID")
    check_in_date: Optional[str] = Field(None, description="Check-in date YYYY-MM-DD")
    check_out_date: Optional[str] = Field(None, description="Check-out date YYYY-MM-DD")
    status: Optional[str] = Field(None, description="Booking status")
    total_price: Optional[float] = Field(None, description="Total booking price")


class ConversationMemory(BaseModel):
    """
    Complete conversation memory state.

    Stored in LangGraph and persisted across turns.
    """
    # Guest information
    guest_name: Optional[str] = Field(None, description="Guest name")
    guest_email: Optional[str] = Field(None, description="Guest email")
    guest_phone: Optional[str] = Field(None, description="Guest phone")
    guest_id: Optional[int] = Field(None, description="Database guest ID")

    # Travel details
    check_in_date: Optional[str] = Field(None, description="Intended check-in date YYYY-MM-DD")
    check_out_date: Optional[str] = Field(None, description="Intended check-out date YYYY-MM-DD")
    party_size: Optional[int] = Field(None, description="Number of guests")

    # Preferences and state
    preferences: GuestPreferences = Field(default_factory=GuestPreferences)
    booking_state: BookingState = Field(default_factory=BookingState)

    # Conversation tracking
    conversation_history: List[ConversationMessage] = Field(
        default_factory=list,
        description="Full conversation history"
    )
    agent_state: str = Field(
        default="greeting",
        description="Agent state: greeting, gathering_dates, gathering_preferences, showing_options, awaiting_confirmation, booking_complete, general_chat"
    )

    # Session tracking
    session_id: str = Field(..., description="Unique session ID")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_message_time: datetime = Field(default_factory=datetime.utcnow)

    # Context
    context: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional context (faq_results, recommended_rooms, etc.)"
    )

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}

    def add_message(self, role: str, content: str) -> None:
        """Add message to conversation history."""
        self.conversation_history.append(
            ConversationMessage(role=role, content=content)
        )
        self.updated_at = datetime.utcnow()
        self.last_message_time = datetime.utcnow()

    def get_conversation_summary(self, last_n: int = 5) -> str:
        """Get last N messages as formatted string for LLM context."""
        recent = self.conversation_history[-last_n:] if self.conversation_history else []
        summary = ""
        for msg in recent:
            role_display = "Guest" if msg.role == "guest" else "Agent"
            summary += f"{role_display}: {msg.content}\n\n"
        return summary

    def is_new_session(self) -> bool:
        """Check if this is first message in session."""
        return len(self.conversation_history) <= 1

    def get_booking_info_summary(self) -> str:
        """Get current booking/travel info as string for LLM."""
        summary = ""
        if self.guest_name:
            summary += f"Guest Name: {self.guest_name}\n"
        if self.check_in_date:
            summary += f"Check-in: {self.check_in_date}\n"
        if self.check_out_date:
            summary += f"Check-out: {self.check_out_date}\n"
        if self.party_size:
            summary += f"Party Size: {self.party_size}\n"
        if self.preferences.budget_max:
            summary += f"Budget: ${self.preferences.budget_min or 0}-${self.preferences.budget_max}/night\n"
        if self.preferences.preferred_view:
            summary += f"Preferred View: {self.preferences.preferred_view}\n"
        if self.booking_state.booking_id:
            summary += f"Booking ID: {self.booking_state.booking_id}\n"
            summary += f"Confirmation: {self.booking_state.confirmation_code}\n"
        return summary


class AgentInput(BaseModel):
    """Input to agent (user message)."""
    session_id: str = Field(..., description="Session ID")
    user_message: str = Field(..., description="User input message")


class AgentOutput(BaseModel):
    """Output from agent (response to user)."""
    response: str = Field(..., description="Agent response message")
    tool_calls: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Tools called during this turn"
    )
    memory_state: ConversationMemory = Field(..., description="Updated memory state")
    session_id: str = Field(..., description="Session ID")
