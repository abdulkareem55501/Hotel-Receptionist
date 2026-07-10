"""
Main Entry Point for AI Hotel Receptionist Backend

Run the application with:
    python main.py

Or with uvicorn:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

import os
import sys
import logging

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Setup logging before anything else
from logging_config import setup_logging
setup_logging()

logger = logging.getLogger(__name__)

# Import FastAPI app
from app import app

# Import configuration
from config import HOST, PORT, ENVIRONMENT, DEBUG


def run_development():
    """Run in development mode with auto-reload."""
    import uvicorn

    logger.info("=" * 70)
    logger.info("Development Server Starting")
    logger.info("=" * 70)
    logger.info(f"Environment: {ENVIRONMENT}")
    logger.info(f"Server: {HOST}:{PORT}")
    logger.info(f"API Docs: http://localhost:{PORT}/docs")
    logger.info("=" * 70)

    try:
        uvicorn.run(
            "app:app",
            host=HOST,
            port=PORT,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        sys.exit(1)


def run_production():
    """Run in production mode without reload."""
    import uvicorn

    logger.info("=" * 70)
    logger.info("Production Server Starting")
    logger.info("=" * 70)
    logger.info(f"Environment: {ENVIRONMENT}")
    logger.info(f"Server: {HOST}:{PORT} (4 workers)")
    logger.info("=" * 70)

    try:
        uvicorn.run(
            "app:app",
            host=HOST,
            port=PORT,
            reload=False,
            workers=4,
            log_level="info"
        )
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    try:
        logger.info("=" * 70)
        logger.info("AI Hotel Receptionist Backend")
        logger.info("=" * 70)

        if ENVIRONMENT == "development":
            run_development()
        else:
            run_production()

    except Exception as e:
        logger.critical(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
