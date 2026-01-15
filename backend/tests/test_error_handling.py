"""
Unit Tests for Error Handling
Tests for consistent error responses, exception handling, and user-friendly error messages
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.exceptions.base import (
    ValidationError,
    AuthenticationError,
    AuthorizationError,
    NotFoundError,
    ConflictError,
    RateLimitError,
    InternalError,
    BadRequestError,
)


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app, raise_server_exceptions=False)


class TestErrorResponseModels:
    """Test error response Pydantic models."""

    def test_error_response_creation(self):
        """Test creating an ErrorResponse with all fields."""
        from app.models.error import ErrorResponse, ErrorDetail

        error_detail = ErrorDetail(
            field="email",
            message="Invalid email format",
            code="INVALID_FORMAT",
            value="invalid-email"
        )

        error_response = ErrorResponse(
            status=400,
            error="Bad Request",
            message="Validation failed",
            code="VALIDATION_ERROR",
            details=[error_detail],
            path="/api/v1/users",
            request_id="req_123"
        )

        assert error_response.status == 400
        assert error_response.error == "Bad Request"
        assert error_response.message == "Validation failed"
        assert error_response.code == "VALIDATION_ERROR"
        assert len(error_response.details) == 1
        assert error_response.details[0].field == "email"
        assert error_response.path == "/api/v1/users"
        assert error_response.request_id == "req_123"

    def test_error_response_minimal(self):
        """Test creating an ErrorResponse with minimal fields."""
        from app.models.error import ErrorResponse

        error_response = ErrorResponse(
            status=500,
            error="Internal Server Error",
            message="An error occurred"
        )

        assert error_response.status == 500
        assert error_response.error == "Internal Server Error"
        assert error_response.message == "An error occurred"
        assert error_response.code is None
        assert error_response.details is None

    def test_error_detail_creation(self):
        """Test creating an ErrorDetail."""
        from app.models.error import ErrorDetail

        detail = ErrorDetail(
            field="password",
            message="Password too short",
            code="TOO_SHORT",
            value="123"
        )

        assert detail.field == "password"
        assert detail.message == "Password too short"
        assert detail.code == "TOO_SHORT"
        assert detail.value == "123"

    def test_error_response_serialization(self):
        """Test that ErrorResponse can be serialized to JSON."""
        from app.models.error import ErrorResponse

        error_response = ErrorResponse(
            status=404,
            error="Not Found",
            message="Resource not found",
            code="NOT_FOUND"
        )

        json_data = error_response.model_dump()
        assert json_data["status"] == 404
        assert json_data["error"] == "Not Found"
        assert "timestamp" in json_data


class TestCustomExceptions:
    """Test custom exception classes."""

    def test_validation_error(self):
        """Test ValidationError exception."""
        error = ValidationError(
            message="Invalid email format",
            field="email",
            value="invalid-email"
        )

        assert error.message == "Invalid email format"
        assert error.code == "VALIDATION_ERROR"
        assert error.status_code == 400
        assert error.field == "email"
        assert error.value == "invalid-email"
        assert error.to_dict()["code"] == "VALIDATION_ERROR"

    def test_authentication_error(self):
        """Test AuthenticationError exception."""
        error = AuthenticationError(
            message="Invalid API key",
            scheme="Bearer"
        )

        assert error.message == "Invalid API key"
        assert error.code == "AUTHENTICATION_ERROR"
        assert error.status_code == 401
        assert error.scheme == "Bearer"

    def test_authorization_error(self):
        """Test AuthorizationError exception."""
        error = AuthorizationError(
            message="Insufficient permissions",
            required_permissions=["admin", "editor"]
        )

        assert error.message == "Insufficient permissions"
        assert error.code == "AUTHORIZATION_ERROR"
        assert error.status_code == 403
        assert error.required_permissions == ["admin", "editor"]

    def test_not_found_error(self):
        """Test NotFoundError exception."""
        error = NotFoundError(
            message="User not found",
            resource_type="User",
            resource_id="123"
        )

        assert error.message == "User not found"
        assert error.code == "NOT_FOUND"
        assert error.status_code == 404
        assert error.resource_type == "User"
        assert error.resource_id == "123"

    def test_conflict_error(self):
        """Test ConflictError exception."""
        error = ConflictError(
            message="Resource already exists",
            conflict_type="duplicate"
        )

        assert error.message == "Resource already exists"
        assert error.code == "CONFLICT"
        assert error.status_code == 409
        assert error.conflict_type == "duplicate"

    def test_rate_limit_error(self):
        """Test RateLimitError exception."""
        error = RateLimitError(
            message="Too many requests",
            retry_after=60
        )

        assert error.message == "Too many requests"
        assert error.code == "RATE_LIMIT_EXCEEDED"
        assert error.status_code == 429
        assert error.retry_after == 60

    def test_internal_error(self):
        """Test InternalError exception."""
        error = InternalError(
            message="Database connection failed",
            reference_id="ref_abc123"
        )

        assert error.message == "Database connection failed"
        assert error.code == "INTERNAL_ERROR"
        assert error.status_code == 500
        assert error.reference_id == "ref_abc123"

    def test_bad_request_error(self):
        """Test BadRequestError exception."""
        error = BadRequestError(
            message="Invalid parameter",
            details=[{"field": "id", "message": "Must be a number"}]
        )

        assert error.message == "Invalid parameter"
        assert error.code == "BAD_REQUEST"
        assert error.status_code == 400
        assert len(error.details) == 1


class TestErrorHandlingEndpoints:
    """Test error handling in API endpoints."""

    def test_list_users_success(self, client):
        """Test listing users successfully."""
        response = client.get("/api/v1/demo/users")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "data" in data

    def test_get_user_success(self, client):
        """Test getting a user successfully."""
        response = client.get("/api/v1/demo/users/1")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == 1
        assert data["name"] == "John Doe"

    def test_get_user_not_found(self, client):
        """Test getting a non-existent user."""
        response = client.get("/api/v1/demo/users/999")
        assert response.status_code == 404
        data = response.json()
        assert data["status"] == 404
        assert data["error"] == "Not Found"
        assert data["code"] == "NOT_FOUND"
        assert "User with ID 999 not found" in data["message"]
        assert "request_id" in data
        assert "timestamp" in data

    def test_create_user_success(self, client):
        """Test creating a user successfully."""
        response = client.post(
            "/api/v1/demo/users",
            json={
                "name": "Test User",
                "email": "test@example.com",
                "age": 25
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test User"
        assert data["email"] == "test@example.com"

    def test_create_user_validation_error(self, client):
        """Test creating a user with invalid data."""
        response = client.post(
            "/api/v1/demo/users",
            json={
                "name": "A",  # Too short (min 2 chars)
                "email": "invalid-email",  # Invalid email
                "age": -5  # Negative age
            }
        )
        assert response.status_code == 422  # Validation error

    def test_create_user_age_validation(self, client):
        """Test creating a user with age under 18."""
        response = client.post(
            "/api/v1/demo/users",
            json={
                "name": "Young User",
                "email": "young@example.com",
                "age": 16
            }
        )
        assert response.status_code == 400
        data = response.json()
        assert data["code"] == "VALIDATION_ERROR"
        assert "18 years old" in data["message"]

    def test_delete_user_not_found(self, client):
        """Test deleting a non-existent user."""
        response = client.delete("/api/v1/demo/users/999")
        assert response.status_code == 404
        data = response.json()
        assert data["code"] == "NOT_FOUND"

    def test_trigger_validation_error(self, client):
        """Test triggering a validation error."""
        response = client.get("/api/v1/demo/trigger-error/validation")
        assert response.status_code == 400
        data = response.json()
        assert data["code"] == "VALIDATION_ERROR"
        assert "Invalid input data" in data["message"]
        assert data["details"] is not None
        assert len(data["details"]) == 2

    def test_trigger_not_found_error(self, client):
        """Test triggering a not found error."""
        response = client.get("/api/v1/demo/trigger-error/not_found")
        assert response.status_code == 404
        data = response.json()
        assert data["code"] == "NOT_FOUND"
        assert "Requested resource not found" in data["message"]

    def test_trigger_bad_request_error(self, client):
        """Test triggering a bad request error."""
        response = client.get("/api/v1/demo/trigger-error/bad_request")
        assert response.status_code == 400
        data = response.json()
        assert data["code"] == "BAD_REQUEST"

    def test_trigger_internal_error(self, client):
        """Test triggering an internal error."""
        response = client.get("/api/v1/demo/trigger-error/internal")
        assert response.status_code == 500
        data = response.json()
        assert data["code"] == "INTERNAL_ERROR"

    def test_trigger_unknown_error_type(self, client):
        """Test triggering an unknown error type."""
        response = client.get("/api/v1/demo/trigger-error/unknown")
        assert response.status_code == 400
        data = response.json()
        assert data["code"] == "BAD_REQUEST"
        assert "Unknown error type" in data["message"]

    def test_health_check_demo(self, client):
        """Test the demo health check endpoint."""
        response = client.get("/api/v1/demo/health-check-demo")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestErrorResponseConsistency:
    """Test that error responses are consistent across different error types."""

    def test_all_errors_have_timestamp(self, client):
        """Test that all error responses include a timestamp."""
        error_types = ["validation", "not_found", "bad_request", "internal"]

        for error_type in error_types:
            response = client.get(f"/api/v1/demo/trigger-error/{error_type}")
            data = response.json()
            assert "timestamp" in data, f"Missing timestamp for {error_type}"

    def test_all_errors_have_request_id(self, client):
        """Test that all error responses include a request ID."""
        error_types = ["validation", "not_found", "bad_request", "internal"]

        for error_type in error_types:
            response = client.get(f"/api/v1/demo/trigger-error/{error_type}")
            data = response.json()
            assert "request_id" in data, f"Missing request_id for {error_type}"
            assert data["request_id"] is not None

    def test_all_errors_have_status(self, client):
        """Test that all error responses include a status code."""
        error_types = ["validation", "not_found", "bad_request", "internal"]

        for error_type in error_types:
            response = client.get(f"/api/v1/demo/trigger-error/{error_type}")
            data = response.json()
            assert "status" in data, f"Missing status for {error_type}"
            assert isinstance(data["status"], int)

    def test_all_errors_have_error_field(self, client):
        """Test that all error responses include an error field."""
        error_types = ["validation", "not_found", "bad_request", "internal"]

        for error_type in error_types:
            response = client.get(f"/api/v1/demo/trigger-error/{error_type}")
            data = response.json()
            assert "error" in data, f"Missing error field for {error_type}"

    def test_all_errors_have_message(self, client):
        """Test that all error responses include a message field."""
        error_types = ["validation", "not_found", "bad_request", "internal"]

        for error_type in error_types:
            response = client.get(f"/api/v1/demo/trigger-error/{error_type}")
            data = response.json()
            assert "message" in data, f"Missing message for {error_type}"
            assert isinstance(data["message"], str)
            assert len(data["message"]) > 0

    def test_all_errors_have_code(self, client):
        """Test that all error responses include a code field."""
        error_types = ["validation", "not_found", "bad_request", "internal"]

        for error_type in error_types:
            response = client.get(f"/api/v1/demo/trigger-error/{error_type}")
            data = response.json()
            assert "code" in data, f"Missing code for {error_type}"
            assert data["code"] is not None


class TestRequestIdHeader:
    """Test that request IDs are properly handled."""

    def test_request_id_in_response(self, client):
        """Test that request ID is included in response headers."""
        response = client.get(
            "/api/v1/demo/users/1",
            headers={"X-Request-ID": "test-request-123"}
        )

        assert response.status_code == 200
        assert "x-request-id" in response.headers
        # The request ID should be preserved or a new one generated
        assert response.headers["x-request-id"] is not None

    def test_request_id_generated_if_not_provided(self, client):
        """Test that a request ID is generated if not provided."""
        response = client.get("/api/v1/demo/users/1")

        assert response.status_code == 200
        assert "x-request-id" in response.headers
        assert len(response.headers["x-request-id"]) > 0


class TestRootEndpoint:
    """Test the root endpoint."""

    def test_root_endpoint(self, client):
        """Test that the root endpoint returns basic info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "PM Agent"
        assert data["version"] == "1.0.0"
        assert "documentation" in data
        assert "health" in data
