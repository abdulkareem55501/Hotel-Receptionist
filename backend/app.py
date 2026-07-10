"""
FastAPI Backend for AI Hotel Receptionist

Main application entry point.

Architecture:
- FastAPI server handling HTTP requests
- WebSocket support for real-time chat
- Session management
- Database initialization
- Error handling and logging
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
import uuid

from config import (
    ALLOWED_ORIGINS, CORS_ALLOW_CREDENTIALS, HOST, PORT,
    ENVIRONMENT, DEBUG, validate_config, HOTEL_NAME
)
from database import init_db, get_db, get_session
from seed_data import seed_database
from agent import get_agent
from memory import ConversationMemory, ConversationMessage
from logging_config import setup_logging

# ============================================================================
# SETUP
# ============================================================================

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Validate configuration
if not validate_config():
    logger.error("Configuration validation failed. Exiting.")
    exit(1)


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    session_id: Optional[str] = Field(None, description="Session ID (auto-generated if not provided)")
    message: str = Field(..., description="User message", min_length=1, max_length=5000)


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    session_id: str
    response: str
    tool_calls: List[dict] = Field(default_factory=list)
    memory_state: Optional[dict] = None
    timestamp: str


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    hotel: str
    environment: str
    version: str = "1.0.0"


class SessionResponse(BaseModel):
    """Session initialization response."""
    session_id: str
    hotel_name: str
    welcome_message: str


class BookingInfo(BaseModel):
    """Booking information."""
    booking_id: int
    confirmation_code: str
    room_number: str
    room_type: str
    check_in_date: str
    check_out_date: str
    total_price: float


# ============================================================================
# STARTUP & SHUTDOWN
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown."""
    # Startup
    logger.info("=" * 60)
    logger.info(f"Starting {HOTEL_NAME} AI Receptionist Backend")
    logger.info("=" * 60)

    try:
        # Initialize database
        init_db()
        logger.info("Database initialized")

        # Seed database
        seed_database()
        logger.info("Database seeded with sample data")

        # Initialize agent
        agent = get_agent()
        logger.info("Agent initialized")

        logger.info("=" * 60)
        logger.info("All systems ready")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise

    yield

    # Shutdown
    logger.info("=" * 60)
    logger.info("Shutting down")
    logger.info("=" * 60)


# ============================================================================
# FASTAPI APP
# ============================================================================

app = FastAPI(
    title="AI Hotel Receptionist",
    description=f"AI-powered receptionist for {HOTEL_NAME}",
    version="1.0.0",
    debug=DEBUG,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=CORS_ALLOW_CREDENTIALS,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Health check endpoint.

    Returns server status and configuration.
    """
    logger.info("🏥 Health check requested")
    return HealthResponse(
        status="healthy",
        hotel=HOTEL_NAME,
        environment=ENVIRONMENT
    )


# ============================================================================
# SESSION MANAGEMENT
# ============================================================================

@app.post("/api/session", response_model=SessionResponse)
async def initialize_session() -> SessionResponse:
    """
    Initialize a new conversation session.

    Returns:
        Session ID and welcome message
    """
    session_id = str(uuid.uuid4())
    logger.info(f" New session created: {session_id}")

    return SessionResponse(
        session_id=session_id,
        hotel_name=HOTEL_NAME,
        welcome_message=f"Welcome to {HOTEL_NAME}! How can I help you with your stay today?"
    )


# ============================================================================
# CHAT ENDPOINTS
# ============================================================================

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Process a chat message and return agent response.

    Args:
        request: ChatRequest with session_id and message

    Returns:
        ChatResponse with agent response and updated state
    """
    # Generate session ID if not provided
    session_id = request.session_id or str(uuid.uuid4())

    logger.info(f"Chat message received (session: {session_id})")
    logger.info(f"   Message: {request.message[:50]}...")

    try:
        # Get agent
        agent = get_agent()

        # Process message
        output = await agent.process_message(session_id, request.message)

        logger.info("Chat processed successfully")

        # Return response
        return ChatResponse(
            session_id=session_id,
            response=output.response,
            tool_calls=[{"name": call.get("name")} for call in output.tool_calls],
            memory_state=output.memory_state.dict() if output.memory_state else None,
            timestamp=str(__import__("datetime").datetime.utcnow())
        )

    except Exception as e:
        logger.error(f"Chat processing failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing message: {str(e)}"
        )


@app.get("/api/chat/history/{session_id}")
async def get_conversation_history(session_id: str) -> dict:
    """
    Retrieve conversation history for a session.

    Args:
        session_id: Session ID

    Returns:
        Conversation history and metadata
    """
    logger.info(f"Retrieving history for session: {session_id}")

    try:
        # Get agent and retrieve session memory
        agent = get_agent()
        if session_id not in agent.memory_store:
            raise HTTPException(status_code=404, detail="Session not found")

        memory = agent.memory_store[session_id]

        return {
            "session_id": session_id,
            "guest_name": memory.guest_name,
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat()
                }
                for msg in memory.conversation_history
            ],
            "message_count": len(memory.conversation_history),
            "current_state": memory.agent_state
        }

    except Exception as e:
        logger.error(f"History retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# VOICE ENDPOINTS
# ============================================================================

from fastapi import File, UploadFile
import base64

@app.post("/api/voice/chat")
async def voice_chat(
    session_id: Optional[str] = None,
    file: UploadFile = File(..., description="Audio file (WAV, MP3, etc.)")
) -> dict:
    """
    Process voice input: transcribe audio, process message, synthesize response.

    Args:
        session_id: Conversation session ID (auto-generated if not provided)
        file: Audio file containing user speech

    Returns:
        Dictionary with transcribed text and response audio (base64)
    """
    session_id = session_id or str(uuid.uuid4())
    logger.info(f"Voice chat received (session: {session_id}, file: {file.filename})")

    try:
        from voice import get_voice_processor

        processor = get_voice_processor()

        # Read audio file
        audio_data = await file.read()
        logger.info(f"Audio file size: {len(audio_data)} bytes")

        # Step 1: Transcribe audio
        user_text = await processor.speech_to_text(audio_data)
        if not user_text:
            raise HTTPException(
                status_code=400,
                detail="Could not transcribe audio. Please try again."
            )

        logger.info(f"Transcribed: {user_text[:100]}")

        # Step 2: Process through chat
        agent = get_agent()
        output = await agent.process_message(session_id, user_text)

        response_text = output.response
        logger.info(f"Response: {response_text[:100]}")

        # Step 3: Synthesize response to speech
        response_audio = await processor.text_to_speech(response_text)

        # Encode audio to base64 for transport
        audio_base64 = None
        if response_audio:
            audio_base64 = base64.b64encode(response_audio).decode('utf-8')

        return {
            "session_id": session_id,
            "transcribed_text": user_text,
            "response_text": response_text,
            "response_audio": audio_base64,
            "audio_type": "mp3",
            "has_audio": audio_base64 is not None,
            "tool_calls": [{"name": call.get("name")} for call in output.tool_calls],
            "timestamp": str(__import__("datetime").datetime.utcnow())
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice chat failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing voice: {str(e)}")


@app.post("/api/voice/transcribe")
async def transcribe_audio(file: UploadFile = File(...)) -> dict:
    """
    Transcribe audio to text (Whisper API).

    Args:
        file: Audio file to transcribe

    Returns:
        Dictionary with transcribed text
    """
    logger.info(f" Transcribe request (file: {file.filename})")

    try:
        from voice import get_voice_processor

        processor = get_voice_processor()

        # Read audio file
        audio_data = await file.read()

        # Transcribe
        text = await processor.speech_to_text(audio_data)
        if not text:
            raise HTTPException(
                status_code=400,
                detail="Could not transcribe audio"
            )

        return {
            "transcribed_text": text,
            "success": True,
            "timestamp": str(__import__("datetime").datetime.utcnow())
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f" Transcription failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/voice/synthesize")
async def synthesize_speech(text: str) -> dict:
    """
    Convert text to speech (Google Cloud TTS).

    Args:
        text: Text to convert to speech

    Returns:
        Dictionary with audio data (base64)
    """
    logger.info(f" Synthesize request (text: {text[:50]}...)")

    try:
        from voice import get_voice_processor

        processor = get_voice_processor()

        # Synthesize
        audio = await processor.text_to_speech(text)
        if not audio:
            raise HTTPException(
                status_code=400,
                detail="Could not synthesize speech"
            )

        # Encode to base64
        audio_base64 = base64.b64encode(audio).decode('utf-8')

        return {
            "audio": audio_base64,
            "audio_type": "mp3",
            "success": True,
            "timestamp": str(__import__("datetime").datetime.utcnow())
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f" Synthesis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/voice/status")
async def voice_status() -> dict:
    """Get voice feature availability status."""
    from voice import get_voice_processor

    processor = get_voice_processor()

    return {
        "speech_to_text": processor.whisper_enabled,
        "text_to_speech": processor.tts_enabled,
        "voice_chat_available": processor.whisper_enabled and processor.tts_enabled,
        "status": "ready" if (processor.whisper_enabled and processor.tts_enabled) else "partial"
    }


# ============================================================================
# BOOKING ENDPOINTS
# ============================================================================

@app.get("/api/availability")
async def check_availability(
    check_in: str,
    check_out: str,
    room_type: Optional[str] = None,
    max_price: Optional[float] = None
) -> dict:
    """
    Check room availability (direct endpoint, also available via chat).

    Args:
        check_in: Check-in date (YYYY-MM-DD)
        check_out: Check-out date (YYYY-MM-DD)
        room_type: Optional room type filter
        max_price: Optional maximum price filter

    Returns:
        Available rooms
    """
    logger.info(f"🔍 Availability check: {check_in} to {check_out}")

    from tools.availability import check_availability as check_avail
    import asyncio

    result = await check_avail(
        check_in_date=check_in,
        check_out_date=check_out,
        room_type=room_type,
        max_price=max_price
    )

    return result


@app.post("/api/booking")
async def create_booking(
    guest_name: str,
    guest_email: EmailStr,
    room_id: int,
    check_in_date: str,
    check_out_date: str,
    number_of_guests: int,
    guest_phone: Optional[str] = None,
    notes: Optional[str] = None
) -> dict:
    """
    Create a new booking (direct endpoint, also available via chat).

    Args:
        guest_name: Guest full name
        guest_email: Guest email
        room_id: Room to book
        check_in_date: Check-in date (YYYY-MM-DD)
        check_out_date: Check-out date (YYYY-MM-DD)
        number_of_guests: Number of guests
        guest_phone: Optional phone number
        notes: Optional special requests

    Returns:
        Booking confirmation
    """
    logger.info(f"📅 Booking request from {guest_email}")

    from tools.booking import manage_booking

    result = await manage_booking(
        action="create",
        guest_name=guest_name,
        guest_email=guest_email,
        guest_phone=guest_phone,
        room_id=room_id,
        check_in_date=check_in_date,
        check_out_date=check_out_date,
        number_of_guests=number_of_guests,
        notes=notes
    )

    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error"))

    return result


# ============================================================================
# INFO ENDPOINTS
# ============================================================================

@app.get("/api/hotel/info")
async def get_hotel_info() -> dict:
    """Get hotel information."""
    from config import HOTEL_NAME, HOTEL_LOCATION, HOTEL_PHONE, HOTEL_EMAIL

    return {
        "name": HOTEL_NAME,
        "location": HOTEL_LOCATION,
        "phone": HOTEL_PHONE,
        "email": HOTEL_EMAIL,
        "amenities": [
            "WiFi",
            "Swimming Pool",
            "Fitness Center",
            "On-site Restaurant",
            "24/7 Room Service",
            "Complimentary Parking",
            "Business Center"
        ]
    }


@app.get("/api/rooms")
async def get_rooms(db = Depends(get_db)) -> dict:
    """Get all available rooms."""
    from models import Room

    rooms = db.query(Room).all()
    return {
        "total_rooms": len(rooms),
        "rooms": [
            {
                "id": r.id,
                "number": r.room_number,
                "type": r.room_type,
                "price": r.price_per_night,
                "capacity": r.capacity,
                "view": r.view
            }
            for r in rooms
        ]
    }


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle uncaught exceptions."""
    logger.error(f" Uncaught exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )


# ============================================================================
# ROOT ENDPOINT
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "AI Hotel Receptionist",
        "hotel": HOTEL_NAME,
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "session": "/api/session",
            "chat": "/api/chat",
            "history": "/api/chat/history/{session_id}",
            "availability": "/api/availability",
            "booking": "/api/booking",
            "rooms": "/api/rooms",
            "hotel_info": "/api/hotel/info"
        },
        "docs": "/docs"
    }


# ============================================================================
# STARTUP/SHUTDOWN LOGGING
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    logger.info("=" * 60)
    logger.info(f"Starting server on {HOST}:{PORT}")
    logger.info("=" * 60)

    uvicorn.run(
        "app:app",
        host=HOST,
        port=PORT,
        reload=DEBUG,
        log_level=logging.getLevelName(logger.level)
    )
