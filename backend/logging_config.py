"""
Logging Configuration

Sets up structured logging for the application.

Logs to:
- Console (stdout) - formatted output
- File - persistent logs
- Structured format - easy to parse

Log Levels:
- DEBUG: Detailed diagnostic information
- INFO: General informational messages
- WARNING: Warning messages
- ERROR: Error messages
- CRITICAL: Critical errors
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime

from config import LOG_LEVEL, LOG_FORMAT, ENVIRONMENT


def setup_logging():
    """Configure application logging to console and file with rotation."""
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    root_logger = logging.getLogger()
    root_logger.setLevel(LOG_LEVEL)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(LOG_LEVEL)
    if hasattr(console_handler.stream, 'reconfigure'):
        try:
            console_handler.stream.reconfigure(encoding='utf-8')
        except Exception:
            pass

    console_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(console_formatter)

    # File handler with rotation
    log_filename = f"logs/hotel_receptionist_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = RotatingFileHandler(
        log_filename,
        maxBytes=10_000_000,
        backupCount=10
    )
    file_handler.setLevel(LOG_LEVEL)

    file_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(file_formatter)

    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

    return root_logger


def silence_external_logs():
    """Reduce verbosity of external library logs."""
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)
    logging.getLogger("google").setLevel(logging.WARNING)


# Setup on import
if __name__ != "__main__":
    setup_logging()
    silence_external_logs()
