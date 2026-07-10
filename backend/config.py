"""
Application Configuration

Manages environment variables and application settings.

Configuration loads from:
1. .env file (highest priority)
2. Environment variables
3. Default values (fallback)

This ensures sensitive data (API keys) is never hardcoded.
"""

import os
from dotenv import load_dotenv
import logging

# Load .env file if it exists
load_dotenv()

logger = logging.getLogger(__name__)


# ============================================================================
# API KEYS & CREDENTIALS
# ============================================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    logger.warning("GEMINI_API_KEY not configured")


# ============================================================================
# DATABASE
# ============================================================================

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hotel_receptionist.db")
ECHO_SQL = os.getenv("ECHO_SQL", "false").lower() == "true"


# ============================================================================
# SERVER & DEPLOYMENT
# ============================================================================

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = ENVIRONMENT == "development"


# ============================================================================
# CORS & SECURITY (for frontend requests)
# ============================================================================

ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://localhost:8000,https://localhost:3000"
).split(",")

CORS_ALLOW_CREDENTIALS = os.getenv("CORS_ALLOW_CREDENTIALS", "true").lower() == "true"


# ============================================================================
# LOGGING
# ============================================================================

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


# ============================================================================
# LLM SETTINGS
# ============================================================================

LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.5-flash")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "1000"))


# ============================================================================
# MCP SETTINGS
# ============================================================================

MCP_TIMEOUT = int(os.getenv("MCP_TIMEOUT", "30"))
MCP_MAX_RETRIES = int(os.getenv("MCP_MAX_RETRIES", "3"))


# ============================================================================
# HOTEL SETTINGS
# ============================================================================

HOTEL_NAME = os.getenv("HOTEL_NAME", "NexCell Premium Hotel")
HOTEL_LOCATION = os.getenv("HOTEL_LOCATION", "San Francisco, CA")
HOTEL_PHONE = os.getenv("HOTEL_PHONE", "+1-555-HOTEL-1")
HOTEL_EMAIL = os.getenv("HOTEL_EMAIL", "reservations@nexcellhotel.com")


# ============================================================================
# EMAIL SETTINGS (for production email sending)
# ============================================================================

EMAIL_PROVIDER = os.getenv("EMAIL_PROVIDER", "mock")  # "mock", "smtp", "sendgrid"
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")



# ============================================================================
# CACHE & PERFORMANCE
# ============================================================================

CACHE_TTL = int(os.getenv("CACHE_TTL", "3600"))
MAX_CONVERSATION_HISTORY = int(os.getenv("MAX_CONVERSATION_HISTORY", "50"))


# ============================================================================
# FEATURE FLAGS
# ============================================================================

ENABLE_VOICE = os.getenv("ENABLE_VOICE", "false").lower() == "true"
ENABLE_ANALYTICS = os.getenv("ENABLE_ANALYTICS", "true").lower() == "true"
ENABLE_BOOKING_CONFIRMATION = os.getenv("ENABLE_BOOKING_CONFIRMATION", "true").lower() == "true"


# ============================================================================
# VALIDATION
# ============================================================================

def validate_config() -> bool:
    """Validate critical configuration."""
    if not GEMINI_API_KEY:
        logger.error("Configuration validation failed: GEMINI_API_KEY not set")
        return False
    return True
