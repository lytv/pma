"""
Error Response Models
Pydantic models for consistent error responses across the API
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """Detailed error information for a specific field or context"""
    field: Optional[str] = Field(None, description="The field that caused the error")
    message: str = Field(..., description="Human-readable error message")
    code: Optional[str] = Field(None, description="Error code for programmatic handling")
    value: Optional[Any] = Field(None, description="The value that caused the error")


class ErrorResponse(BaseModel):
    """
    Standard error response format for all API errors

    This model ensures consistent error formatting across all API endpoints,
    making it easier for clients to handle errors programmatically and
    display user-friendly messages.
    """
    timestamp: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat() + "Z",
        description="ISO 8601 timestamp of when the error occurred"
    )
    status: int = Field(
        ...,
        description="HTTP status code",
        ge=100,
        le=599
    )
    error: str = Field(
        ...,
        description="HTTP status error name (e.g., 'Bad Request', 'Not Found')",
        min_length=1
    )
    message: str = Field(
        ...,
        description="User-friendly error message",
        min_length=1
    )
    code: Optional[str] = Field(
        None,
        description="Application-specific error code for programmatic handling"
    )
    details: Optional[List[ErrorDetail]] = Field(
        None,
        description="Detailed error information for validation errors"
    )
    path: Optional[str] = Field(
        None,
        description="The API path that caused the error"
    )
    request_id: Optional[str] = Field(
        None,
        description="Unique request ID for tracing"
    )
    debug: Optional[str] = Field(
        None,
        description="Detailed debug information (only in development mode)"
    )

    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "timestamp": "2024-01-15T10:30:00Z",
                    "status": 400,
                    "error": "Bad Request",
                    "message": "Invalid input provided",
                    "code": "VALIDATION_ERROR",
                    "details": [
                        {
                            "field": "email",
                            "message": "Invalid email format",
                            "code": "INVALID_FORMAT",
                            "value": "invalid-email"
                        }
                    ],
                    "path": "/api/v1/users",
                    "request_id": "req_abc123"
                }
            ]
        }


class ValidationErrorResponse(ErrorResponse):
    """Specialized error response for validation errors"""
    code: str = Field(default="VALIDATION_ERROR", description="Error code")


class AuthenticationErrorResponse(ErrorResponse):
    """Specialized error response for authentication errors"""
    code: str = Field(default="AUTHENTICATION_ERROR", description="Error code")


class AuthorizationErrorResponse(ErrorResponse):
    """Specialized error response for authorization errors"""
    code: str = Field(default="AUTHORIZATION_ERROR", description="Error code")


class NotFoundErrorResponse(ErrorResponse):
    """Specialized error response for resource not found errors"""
    code: str = Field(default="NOT_FOUND", description="Error code")


class ConflictErrorResponse(ErrorResponse):
    """Specialized error response for conflict errors (e.g., duplicate resources)"""
    code: str = Field(default="CONFLICT", description="Error code")


class RateLimitErrorResponse(ErrorResponse):
    """Specialized error response for rate limiting errors"""
    retry_after: Optional[int] = Field(
        None,
        description="Seconds until the client can retry"
    )
    code: str = Field(default="RATE_LIMIT_EXCEEDED", description="Error code")


class InternalErrorResponse(ErrorResponse):
    """Specialized error response for internal server errors"""
    code: str = Field(default="INTERNAL_ERROR", description="Error code")
    reference_id: Optional[str] = Field(
        None,
        description="Reference ID for the error log"
    )


class SuccessResponse(BaseModel):
    """Standard success response format"""
    success: bool = Field(default=True, description="Indicates the operation was successful")
    message: Optional[str] = Field(None, description="Optional success message")
    data: Optional[Dict[str, Any]] = Field(None, description="Response data")


class HealthCheckResponse(BaseModel):
    """Health check response model"""
    status: str = Field(..., description="Overall health status")
    version: str = Field(..., description="API version")
    timestamp: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat() + "Z",
        description="Current timestamp"
    )
    services: Dict[str, Dict[str, Any]] = Field(
        default_factory=dict,
        description="Status of individual services"
    )
