"""
Base Exception Classes
Custom exception hierarchy for the PM Agent API
"""


class PMABaseException(Exception):
    """
    Base exception for all PM Agent exceptions

    All custom exceptions should inherit from this class to ensure
    consistent error handling across the application.
    """

    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        details: list = None,
        debug: str = None
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or []
        self.debug = debug
        super().__init__(self.message)

    def to_dict(self) -> dict:
        """Convert exception to dictionary for logging or response"""
        return {
            "message": self.message,
            "code": self.code,
            "status_code": self.status_code,
            "details": self.details,
            "debug": self.debug
        }

    def __str__(self) -> str:
        return f"[{self.code}] {self.message}"


class ValidationError(PMABaseException):
    """Raised when input validation fails"""

    def __init__(
        self,
        message: str = "Validation error",
        details: list = None,
        field: str = None,
        value: str = None
    ):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            status_code=400,
            details=details
        )
        self.field = field
        self.value = value


class AuthenticationError(PMABaseException):
    """Raised when authentication fails"""

    def __init__(
        self,
        message: str = "Authentication failed",
        details: list = None,
        scheme: str = "Bearer"
    ):
        super().__init__(
            message=message,
            code="AUTHENTICATION_ERROR",
            status_code=401,
            details=details
        )
        self.scheme = scheme


class AuthorizationError(PMABaseException):
    """Raised when user is not authorized to perform an action"""

    def __init__(
        self,
        message: str = "Not authorized to perform this action",
        details: list = None,
        required_permissions: list = None
    ):
        super().__init__(
            message=message,
            code="AUTHORIZATION_ERROR",
            status_code=403,
            details=details
        )
        self.required_permissions = required_permissions or []


class NotFoundError(PMABaseException):
    """Raised when a resource is not found"""

    def __init__(
        self,
        message: str = "Resource not found",
        details: list = None,
        resource_type: str = None,
        resource_id: str = None
    ):
        super().__init__(
            message=message,
            code="NOT_FOUND",
            status_code=404,
            details=details
        )
        self.resource_type = resource_type
        self.resource_id = resource_id


class ConflictError(PMABaseException):
    """Raised when there's a conflict (e.g., duplicate resource)"""

    def __init__(
        self,
        message: str = "Resource conflict",
        details: list = None,
        conflict_type: str = None
    ):
        super().__init__(
            message=message,
            code="CONFLICT",
            status_code=409,
            details=details
        )
        self.conflict_type = conflict_type


class RateLimitError(PMABaseException):
    """Raised when rate limit is exceeded"""

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: int = 60,
        details: list = None
    ):
        super().__init__(
            message=message,
            code="RATE_LIMIT_EXCEEDED",
            status_code=429,
            details=details
        )
        self.retry_after = retry_after


class InternalError(PMABaseException):
    """Raised for internal server errors"""

    def __init__(
        self,
        message: str = "An internal error occurred",
        details: list = None,
        reference_id: str = None
    ):
        super().__init__(
            message=message,
            code="INTERNAL_ERROR",
            status_code=500,
            details=details
        )
        self.reference_id = reference_id


class ServiceUnavailableError(PMABaseException):
    """Raised when a service is temporarily unavailable"""

    def __init__(
        self,
        message: str = "Service temporarily unavailable",
        details: list = None,
        service_name: str = None
    ):
        super().__init__(
            message=message,
            code="SERVICE_UNAVAILABLE",
            status_code=503,
            details=details
        )
        self.service_name = service_name


class BadRequestError(PMABaseException):
    """Raised for general bad request errors"""

    def __init__(
        self,
        message: str = "Bad request",
        details: list = None
    ):
        super().__init__(
            message=message,
            code="BAD_REQUEST",
            status_code=400,
            details=details
        )


class TimeoutError(PMABaseException):
    """Raised when an operation times out"""

    def __init__(
        self,
        message: str = "Operation timed out",
        details: list = None,
        timeout_seconds: int = None
    ):
        super().__init__(
            message=message,
            code="TIMEOUT",
            status_code=408,
            details=details
        )
        self.timeout_seconds = timeout_seconds


class FileOperationError(PMABaseException):
    """Raised for file operation errors"""

    def __init__(
        self,
        message: str = "File operation failed",
        details: list = None,
        file_path: str = None,
        operation: str = None
    ):
        super().__init__(
            message=message,
            code="FILE_OPERATION_ERROR",
            status_code=500,
            details=details
        )
        self.file_path = file_path
        self.operation = operation


class DatabaseError(PMABaseException):
    """Raised for database operation errors"""

    def __init__(
        self,
        message: str = "Database operation failed",
        details: list = None,
        operation: str = None,
        table: str = None
    ):
        super().__init__(
            message=message,
            code="DATABASE_ERROR",
            status_code=500,
            details=details
        )
        self.operation = operation
        self.table = table
