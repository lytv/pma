"""
Exception Handlers
FastAPI exception handlers for consistent error responses
"""

import logging
import traceback
import sys
from typing import Any, Dict, Optional
from uuid import uuid4

from fastapi import Request, FastAPI
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.models.error import ErrorResponse, ErrorDetail
from app.exceptions.base import (
    PMABaseException,
    ValidationError,
    AuthenticationError,
    AuthorizationError,
    NotFoundError,
    ConflictError,
    RateLimitError,
    InternalError,
    ServiceUnavailableError,
    BadRequestError,
    TimeoutError,
    FileOperationError,
    DatabaseError,
)
from app.core.logging import get_logger

logger = get_logger(__name__)


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """
    Middleware for consistent error handling across all requests

    This middleware:
    - Adds a unique request ID to each request
    - Catches and handles all unhandled exceptions
    - Logs errors with context
    - Returns consistent error responses
    """

    def __init__(self, app: ASGIApp, debug: bool = False):
        super().__init__(app)
        self.debug = debug

    async def dispatch(self, request: Request, call_next):
        # Generate or extract request ID
        request_id = request.headers.get("X-Request-ID", str(uuid4()))
        request.state.request_id = request_id

        # Add request ID to response headers
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id

        return response


def create_error_response(
    status_code: int,
    error: str,
    message: str,
    code: str = None,
    details: list = None,
    path: str = None,
    request_id: str = None,
    debug: str = None
) -> Dict[str, Any]:
    """
    Create a standardized error response dictionary

    Args:
        status_code: HTTP status code
        error: HTTP error name (e.g., 'Bad Request')
        message: User-friendly error message
        code: Application-specific error code
        details: List of detailed error information
        path: Request path
        request_id: Unique request identifier
        debug: Debug information (only shown in debug mode)

    Returns:
        Dictionary formatted as ErrorResponse
    """
    error_details = []
    if details:
        for detail in details:
            if isinstance(detail, dict):
                error_details.append(ErrorDetail(**detail))
            else:
                error_details.append(ErrorDetail(message=str(detail)))

    response_data = {
        "timestamp": __import__("datetime").datetime.utcnow().isoformat() + "Z",
        "status": status_code,
        "error": error,
        "message": message,
        "code": code,
        "path": path,
        "request_id": request_id,
    }

    if error_details:
        response_data["details"] = [d.model_dump() for d in error_details]

    if debug and __import__("os").environ.get("ENVIRONMENT", "development") == "development":
        response_data["debug"] = debug

    return response_data


def get_http_status_info(status_code: int) -> tuple:
    """
    Get HTTP status name and code prefix for a status code

    Args:
        status_code: HTTP status code

    Returns:
        Tuple of (status_name, error_code_prefix)
    """
    status_map = {
        400: ("Bad Request", "BAD_REQUEST"),
        401: ("Unauthorized", "AUTHENTICATION_ERROR"),
        403: ("Forbidden", "AUTHORIZATION_ERROR"),
        404: ("Not Found", "NOT_FOUND"),
        405: ("Method Not Allowed", "METHOD_NOT_ALLOWED"),
        409: ("Conflict", "CONFLICT"),
        422: ("Unprocessable Entity", "VALIDATION_ERROR"),
        429: ("Too Many Requests", "RATE_LIMIT_EXCEEDED"),
        500: ("Internal Server Error", "INTERNAL_ERROR"),
        502: ("Bad Gateway", "BAD_GATEWAY"),
        503: ("Service Unavailable", "SERVICE_UNAVAILABLE"),
        504: ("Gateway Timeout", "TIMEOUT"),
    }

    default_status_map = {
        4: ("Client Error", "CLIENT_ERROR"),
        5: ("Server Error", "SERVER_ERROR"),
    }

    if status_code in status_map:
        return status_map[status_code]

    # Handle unknown status codes
    status_class = status_code // 100
    if status_class in default_status_map:
        return default_status_map[status_class]

    return ("Error", "ERROR")


def setup_exception_handlers(app: FastAPI, debug: bool = False) -> None:
    """
    Configure exception handlers for the FastAPI application

    Args:
        app: FastAPI application instance
        debug: Whether to include debug information in responses
    """

    @app.exception_handler(ValidationError)
    async def validation_exception_handler(request: Request, exc: ValidationError):
        """Handle validation errors"""
        logger.warning(
            f"Validation error: {exc.message}",
            extra={
                "code": exc.code,
                "status_code": exc.status_code,
                "path": request.url.path,
                "details": exc.details,
            }
        )

        return JSONResponse(
            status_code=exc.status_code,
            headers={"X-Request-ID": getattr(request.state, "request_id", None)},
            content=create_error_response(
                status_code=exc.status_code,
                error=get_http_status_info(exc.status_code)[0],
                message=exc.message,
                code=exc.code,
                details=exc.details,
                path=request.url.path,
                request_id=getattr(request.state, "request_id", None),
                debug=traceback.format_exc() if debug else None
            )
        )

    @app.exception_handler(AuthenticationError)
    async def authentication_exception_handler(request: Request, exc: AuthenticationError):
        """Handle authentication errors"""
        logger.warning(
            f"Authentication error: {exc.message}",
            extra={
                "code": exc.code,
                "status_code": exc.status_code,
                "path": request.url.path,
            }
        )

        return JSONResponse(
            status_code=exc.status_code,
            headers={"X-Request-ID": getattr(request.state, "request_id", None)},
            content=create_error_response(
                status_code=exc.status_code,
                error=get_http_status_info(exc.status_code)[0],
                message=exc.message,
                code=exc.code,
                details=exc.details,
                path=request.url.path,
                request_id=getattr(request.state, "request_id", None),
                debug=traceback.format_exc() if debug else None
            )
        )

    @app.exception_handler(AuthorizationError)
    async def authorization_exception_handler(request: Request, exc: AuthorizationError):
        """Handle authorization errors"""
        logger.warning(
            f"Authorization error: {exc.message}",
            extra={
                "code": exc.code,
                "status_code": exc.status_code,
                "path": request.url.path,
                "required_permissions": exc.required_permissions,
            }
        )

        return JSONResponse(
            status_code=exc.status_code,
            headers={"X-Request-ID": getattr(request.state, "request_id", None)},
            content=create_error_response(
                status_code=exc.status_code,
                error=get_http_status_info(exc.status_code)[0],
                message=exc.message,
                code=exc.code,
                details=exc.details,
                path=request.url.path,
                request_id=getattr(request.state, "request_id", None),
                debug=traceback.format_exc() if debug else None
            )
        )

    @app.exception_handler(NotFoundError)
    async def not_found_exception_handler(request: Request, exc: NotFoundError):
        """Handle not found errors"""
        logger.warning(
            f"Not found error: {exc.message}",
            extra={
                "code": exc.code,
                "status_code": exc.status_code,
                "path": request.url.path,
                "resource_type": exc.resource_type,
                "resource_id": exc.resource_id,
            }
        )

        return JSONResponse(
            status_code=exc.status_code,
            headers={"X-Request-ID": getattr(request.state, "request_id", None)},
            content=create_error_response(
                status_code=exc.status_code,
                error=get_http_status_info(exc.status_code)[0],
                message=exc.message,
                code=exc.code,
                details=exc.details,
                path=request.url.path,
                request_id=getattr(request.state, "request_id", None),
                debug=traceback.format_exc() if debug else None
            )
        )

    @app.exception_handler(ConflictError)
    async def conflict_exception_handler(request: Request, exc: ConflictError):
        """Handle conflict errors"""
        logger.warning(
            f"Conflict error: {exc.message}",
            extra={
                "code": exc.code,
                "status_code": exc.status_code,
                "path": request.url.path,
                "conflict_type": exc.conflict_type,
            }
        )

        return JSONResponse(
            status_code=exc.status_code,
            headers={"X-Request-ID": getattr(request.state, "request_id", None)},
            content=create_error_response(
                status_code=exc.status_code,
                error=get_http_status_info(exc.status_code)[0],
                message=exc.message,
                code=exc.code,
                details=exc.details,
                path=request.url.path,
                request_id=getattr(request.state, "request_id", None),
                debug=traceback.format_exc() if debug else None
            )
        )

    @app.exception_handler(RateLimitError)
    async def rate_limit_exception_handler(request: Request, exc: RateLimitError):
        """Handle rate limit errors"""
        logger.warning(
            f"Rate limit exceeded: {exc.message}",
            extra={
                "code": exc.code,
                "status_code": exc.status_code,
                "path": request.url.path,
                "retry_after": exc.retry_after,
            }
        )

        response = JSONResponse(
            status_code=exc.status_code,
            headers={
                "X-Request-ID": getattr(request.state, "request_id", None),
                "Retry-After": str(exc.retry_after),
            },
            content=create_error_response(
                status_code=exc.status_code,
                error=get_http_status_info(exc.status_code)[0],
                message=exc.message,
                code=exc.code,
                details=exc.details,
                path=request.url.path,
                request_id=getattr(request.state, "request_id", None),
                debug=traceback.format_exc() if debug else None
            )
        )

        return response

    @app.exception_handler(BadRequestError)
    async def bad_request_exception_handler(request: Request, exc: BadRequestError):
        """Handle bad request errors"""
        logger.warning(
            f"Bad request: {exc.message}",
            extra={
                "code": exc.code,
                "status_code": exc.status_code,
                "path": request.url.path,
                "details": exc.details,
            }
        )

        return JSONResponse(
            status_code=exc.status_code,
            headers={"X-Request-ID": getattr(request.state, "request_id", None)},
            content=create_error_response(
                status_code=exc.status_code,
                error=get_http_status_info(exc.status_code)[0],
                message=exc.message,
                code=exc.code,
                details=exc.details,
                path=request.url.path,
                request_id=getattr(request.state, "request_id", None),
                debug=traceback.format_exc() if debug else None
            )
        )

    @app.exception_handler(TimeoutError)
    async def timeout_exception_handler(request: Request, exc: TimeoutError):
        """Handle timeout errors"""
        logger.warning(
            f"Timeout error: {exc.message}",
            extra={
                "code": exc.code,
                "status_code": exc.status_code,
                "path": request.url.path,
                "timeout_seconds": exc.timeout_seconds,
            }
        )

        return JSONResponse(
            status_code=exc.status_code,
            headers={"X-Request-ID": getattr(request.state, "request_id", None)},
            content=create_error_response(
                status_code=exc.status_code,
                error=get_http_status_info(exc.status_code)[0],
                message=exc.message,
                code=exc.code,
                details=exc.details,
                path=request.url.path,
                request_id=getattr(request.state, "request_id", None),
                debug=traceback.format_exc() if debug else None
            )
        )

    @app.exception_handler(ServiceUnavailableError)
    async def service_unavailable_exception_handler(request: Request, exc: ServiceUnavailableError):
        """Handle service unavailable errors"""
        logger.error(
            f"Service unavailable: {exc.message}",
            extra={
                "code": exc.code,
                "status_code": exc.status_code,
                "path": request.url.path,
                "service_name": exc.service_name,
            }
        )

        return JSONResponse(
            status_code=exc.status_code,
            headers={"X-Request-ID": getattr(request.state, "request_id", None)},
            content=create_error_response(
                status_code=exc.status_code,
                error=get_http_status_info(exc.status_code)[0],
                message=exc.message,
                code=exc.code,
                details=exc.details,
                path=request.url.path,
                request_id=getattr(request.state, "request_id", None),
                debug=traceback.format_exc() if debug else None
            )
        )

    @app.exception_handler(PMABaseException)
    async def pma_base_exception_handler(request: Request, exc: PMABaseException):
        """Handle all PMABaseException subclasses"""
        logger.error(
            f"PM Agent exception: {exc.message}",
            extra={
                "code": exc.code,
                "status_code": exc.status_code,
                "path": request.url.path,
                "details": exc.details,
            }
        )

        return JSONResponse(
            status_code=exc.status_code,
            headers={"X-Request-ID": getattr(request.state, "request_id", None)},
            content=create_error_response(
                status_code=exc.status_code,
                error=get_http_status_info(exc.status_code)[0],
                message=exc.message,
                code=exc.code,
                details=exc.details,
                path=request.url.path,
                request_id=getattr(request.state, "request_id", None),
                debug=traceback.format_exc() if debug else None
            )
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Handle all unhandled exceptions"""
        reference_id = str(uuid4())

        logger.error(
            f"Unhandled exception: {str(exc)}",
            extra={
                "reference_id": reference_id,
                "path": request.url.path,
                "exception_type": type(exc).__name__,
                "traceback": traceback.format_exc(),
            }
        )

        # Don't expose internal errors in production
        message = "An internal error occurred" if not debug else str(exc)
        debug_info = traceback.format_exc() if debug else None

        return JSONResponse(
            status_code=500,
            headers={"X-Request-ID": getattr(request.state, "request_id", None)},
            content=create_error_response(
                status_code=500,
                error=get_http_status_info(500)[0],
                message=message,
                code="INTERNAL_ERROR",
                path=request.url.path,
                request_id=getattr(request.state, "request_id", None),
                debug=debug_info
            )
        )
