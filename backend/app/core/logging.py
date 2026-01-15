"""Logging configuration."""
import sys
from loguru import logger
from app.core.config import settings


class RequestIdLogFilter:
    """Log filter to add request ID to log records."""

    def __init__(self):
        self.request_id = None

    def set_request_id(self, request_id: str):
        """Set the request ID for the current context."""
        self.request_id = request_id

    def filter(self, record: "loguru.Record") -> bool:
        """Filter log record to add request ID."""
        record.request_id = self.request_id or "N/A"
        return True


# Global request ID filter instance
request_id_filter = RequestIdLogFilter()


def setup_logging():
    """Configure application logging."""
    # Remove default handler
    logger.remove()

    # Define log format
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{message}</cyan> | "
        "<magenta>{extra[request_id]}</magenta>"
    )

    # Add console handler
    logger.add(
        sys.stdout,
        format=log_format,
        level=settings.LOG_LEVEL,
        colorize=True,
        filter=request_id_filter.filter
    )

    # Add file handler for all logs
    logger.add(
        "logs/app.log",
        format=log_format,
        level=settings.LOG_LEVEL,
        rotation="10 MB",
        retention="10 days",
        filter=request_id_filter.filter
    )

    # Add file handler for errors only
    logger.add(
        "logs/error.log",
        format=log_format,
        level="ERROR",
        rotation="10 MB",
        retention="10 days",
        filter=request_id_filter.filter
    )

    return logger


def get_logger(name: str):
    """Get a logger instance with the given name."""
    return logger.bind(request_id="N/A")


def set_request_id(request_id: str):
    """Set the request ID for the current logging context."""
    request_id_filter.set_request_id(request_id)


def log_with_context(logger: "loguru.Logger", level: str, message: str, **kwargs):
    """Log a message with additional context."""
    extra_data = {"request_id": request_id_filter.request_id}
    extra_data.update(kwargs)
    getattr(logger, level)(message, extra=extra_data)
