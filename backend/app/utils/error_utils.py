"""
Error Utilities and Helpers
Helper functions for error handling and formatting
"""

import traceback
from typing import Any, Dict, List, Optional, Type
from uuid import uuid4

from app.exceptions.base import PMABaseException
from app.models.error import ErrorDetail, ErrorResponse


def format_exception(exc: Exception) -> ErrorResponse:
    """
    Format an exception into an ErrorResponse

    Args:
        exc: The exception to format

    Returns:
        ErrorResponse with formatted error information
    """
    if isinstance(exc, PMABaseException):
        return ErrorResponse(
            status=exc.status_code,
            error=get_status_name(exc.status_code),
            message=exc.message,
            code=exc.code,
            details=[
                ErrorDetail(**detail) if isinstance(detail, dict) else ErrorDetail(message=str(detail))
                for detail in exc.details
            ],
            debug=exc.debug
        )

    # Generic exception
    return ErrorResponse(
        status=500,
        error="Internal Server Error",
        message="An unexpected error occurred",
        code="INTERNAL_ERROR",
        debug=traceback.format_exc() if _is_debug_mode() else None
    )


def get_status_name(status_code: int) -> str:
    """
    Get the HTTP status name for a status code

    Args:
        status_code: HTTP status code

    Returns:
        Status name string
    """
    status_map = {
        400: "Bad Request",
        401: "Unauthorized",
        403: "Forbidden",
        404: "Not Found",
        405: "Method Not Allowed",
        409: "Conflict",
        422: "Unprocessable Entity",
        429: "Too Many Requests",
        500: "Internal Server Error",
        502: "Bad Gateway",
        503: "Service Unavailable",
        504: "Gateway Timeout",
    }
    return status_map.get(status_code, "Error")


def get_error_code(status_code: int, default_code: str = "ERROR") -> str:
    """
    Get a standard error code for a status code

    Args:
        status_code: HTTP status code
        default_code: Default code to use if not found

    Returns:
        Error code string
    """
    code_map = {
        400: "BAD_REQUEST",
        401: "AUTHENTICATION_ERROR",
        403: "AUTHORIZATION_ERROR",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        409: "CONFLICT",
        422: "VALIDATION_ERROR",
        429: "RATE_LIMIT_EXCEEDED",
        500: "INTERNAL_ERROR",
        502: "BAD_GATEWAY",
        503: "SERVICE_UNAVAILABLE",
        504: "TIMEOUT",
    }
    return code_map.get(status_code, default_code)


def extract_validation_errors(errors: List[Dict[str, Any]]) -> List[ErrorDetail]:
    """
    Extract validation errors from a list of error dictionaries

    Args:
        errors: List of error dictionaries (e.g., from Pydantic validation)

    Returns:
        List of ErrorDetail objects
    """
    error_details = []

    for error in errors:
        if isinstance(error, dict):
            field = error.get("loc", [""])[-1] if error.get("loc") else None
            message = error.get("msg", "Invalid value")
            code = error.get("type", "validation_error")

            error_details.append(ErrorDetail(
                field=field,
                message=message,
                code=code
            ))

    return error_details


def create_error_detail(
    field: Optional[str] = None,
    message: str = "Invalid value",
    code: Optional[str] = None,
    value: Any = None
) -> ErrorDetail:
    """
    Create an ErrorDetail object

    Args:
        field: Field name that caused the error
        message: Error message
        code: Error code
        value: Invalid value

    Returns:
        ErrorDetail object
    """
    return ErrorDetail(
        field=field,
        message=message,
        code=code or "INVALID_VALUE",
        value=value
    )


def create_error_response(
    status_code: int,
    message: str,
    code: Optional[str] = None,
    details: Optional[List[ErrorDetail]] = None,
    path: Optional[str] = None,
    request_id: Optional[str] = None
) -> ErrorResponse:
    """
    Create an ErrorResponse object

    Args:
        status_code: HTTP status code
        message: User-friendly error message
        code: Application-specific error code
        details: List of ErrorDetail objects
        path: Request path
        request_id: Request ID

    Returns:
        ErrorResponse object
    """
    return ErrorResponse(
        status=status_code,
        error=get_status_name(status_code),
        message=message,
        code=code or get_error_code(status_code),
        details=details,
        path=path,
        request_id=request_id
    )


def generate_reference_id() -> str:
    """
    Generate a unique reference ID for error tracking

    Returns:
        Unique reference ID string
    """
    return f"ref_{uuid4().hex[:12]}"


def _is_debug_mode() -> bool:
    """Check if the application is running in debug mode."""
    import os
    return os.environ.get("DEBUG", "false").lower() == "true"


def get_client_ip(request) -> Optional[str]:
    """
    Get the client IP address from a request

    Args:
        request: FastAPI request object

    Returns:
        Client IP address or None
    """
    # Check for forwarded headers (when behind proxy)
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()

    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip

    # Fall back to direct connection
    if hasattr(request, "client"):
        return request.client.host

    return None


def sanitize_error_message(message: str, sensitive_keys: List[str] = None) -> str:
    """
    Sanitize an error message to remove sensitive information

    Args:
        message: Original error message
        sensitive_keys: List of keys to redact (e.g., ['password', 'api_key'])

    Returns:
        Sanitized error message
    """
    if not sensitive_keys:
        sensitive_keys = ['password', 'token', 'api_key', 'secret', 'credential']

    sanitized = message
    for key in sensitive_keys:
        # Pattern to match key=value pairs
        import re
        pattern = rf'({key}\s*[=:]\s*)[^\s,;"\']+'
        sanitized = re.sub(pattern, r'\1[REDACTED]', sanitized, flags=re.IGNORECASE)

    return sanitized


class ErrorContext:
    """
    Context manager for error handling

    Usage:
        with ErrorContext(request_id="req_123", operation="user_create"):
            # Code that might raise an exception
            pass
    """

    def __init__(self, **context):
        self.context = context
        self.request_id = context.get("request_id")
        self.operation = context.get("operation")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type and exc_val:
            # Log the exception with context
            import logging
            logger = logging.getLogger(__name__)
            logger.error(
                f"Error in operation '{self.operation}': {str(exc_val)}",
                extra={
                    "extra_data": {
                        **self.context,
                        "exception_type": exc_type.__name__,
                        "exception_message": str(exc_val),
                        "traceback": traceback.format_exc(),
                    }
                }
            )
        return False  # Don't suppress exceptions
