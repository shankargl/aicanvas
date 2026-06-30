"""
Structured logging configuration for the application.
Reusable across all backend modules.
"""
import logging
import sys


def setup_logger(name: str = "air-canvas") -> logging.Logger:
    """Create a logger with consistent formatting and level."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Console handler with colour-like formatting
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)-8s %(name)s | %(message)s",
        datefmt="%H:%M:%S"
    )
    handler.setFormatter(formatter)

    # Avoid duplicate handlers on re-import
    if not logger.handlers:
        logger.addHandler(handler)

    return logger


logger = setup_logger()
