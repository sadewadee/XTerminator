"""
Logging Configuration

Structured logging with Loguru for better debugging and monitoring
"""

import sys
from pathlib import Path
from loguru import logger
from src.config.settings import settings


def setup_logging(log_level: str = None, log_file: str = "logs/xhumans.log"):
    """
    Configure logging for the application

    Args:
        log_level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file
    """
    # Remove default handler
    logger.remove()

    # Use configured log level or default from settings
    level = log_level or settings.LOG_LEVEL

    # Console handler with colors
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=level,
        colorize=True,
    )

    # File handler
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=level,
        rotation="10 MB",  # Rotate after 10MB
        retention="30 days",  # Keep logs for 30 days
        compression="zip",  # Compress rotated logs
    )

    # JSON handler for production monitoring
    if settings.is_production:
        logger.add(
            "logs/xhumans_json.log",
            format="{message}",
            level="INFO",
            serialize=True,  # JSON format
            rotation="50 MB",
            retention="60 days",
        )

    logger.info(f"Logging initialized: level={level}, file={log_file}")

    return logger


# Initialize logger on import
setup_logging()
