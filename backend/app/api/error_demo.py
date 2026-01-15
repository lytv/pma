"""
Error Handling Demo Router
Demonstrates consistent error handling across API endpoints
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, EmailStr

from app.exceptions.base import (
    NotFoundError,
    ValidationError,
    BadRequestError,
    InternalError,
)
from app.models.error import ErrorResponse

router = APIRouter()


# Example data models
class UserCreateRequest(BaseModel):
    """Request model for creating a user"""
    name: str = Field(..., min_length=2, max_length=100, description="User's full name")
    email: EmailStr = Field(..., description="User's email address")
    age: int = Field(None, ge=0, le=150, description="User's age")


class UserResponse(BaseModel):
    """Response model for user data"""
    id: int
    name: str
    email: str
    age: int = None


# Mock database
mock_users = {
    1: {"id": 1, "name": "John Doe", "email": "john@example.com", "age": 30},
    2: {"id": 2, "name": "Jane Smith", "email": "jane@example.com", "age": 25},
}


@router.get("/users", response_model=dict)
async def list_users():
    """
    List all users

    Returns a list of all users in the system.
    """
    return {"success": True, "data": list(mock_users.values())}


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    """
    Get a user by ID

    Raises:
        NotFoundError: If user with given ID doesn't exist
    """
    if user_id not in mock_users:
        raise NotFoundError(
            message=f"User with ID {user_id} not found",
            resource_type="User",
            resource_id=str(user_id)
        )

    return mock_users[user_id]


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(request: UserCreateRequest):
    """
    Create a new user

    Args:
        request: User creation request with name, email, and optional age

    Raises:
        ValidationError: If validation fails
        BadRequestError: If user with email already exists
    """
    # Example validation
    if request.age is not None and request.age < 18:
        raise ValidationError(
            message="User must be at least 18 years old",
            field="age",
            value=request.age
        )

    # Check for duplicate email (mock)
    for user in mock_users.values():
        if user["email"] == request.email:
            raise BadRequestError(
                message="A user with this email already exists",
                details=[{"field": "email", "message": "Email already registered"}]
            )

    # Create new user (mock)
    new_id = max(mock_users.keys()) + 1 if mock_users else 1
    new_user = {
        "id": new_id,
        "name": request.name,
        "email": request.email,
        "age": request.age
    }
    mock_users[new_id] = new_user

    return new_user


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int):
    """
    Delete a user by ID

    Raises:
        NotFoundError: If user with given ID doesn't exist
    """
    if user_id not in mock_users:
        raise NotFoundError(
            message=f"User with ID {user_id} not found",
            resource_type="User",
            resource_id=str(user_id)
        )

    del mock_users[user_id]


@router.get("/trigger-error/{error_type}")
async def trigger_error(error_type: str):
    """
    Demo endpoint to trigger different error types

    Args:
        error_type: Type of error to trigger

    Raises:
        Various PMABaseException subclasses based on error_type
    """
    error_types = {
        "validation": ValidationError(
            message="Invalid input data",
            details=[
                {"field": "field1", "message": "Field is required"},
                {"field": "field2", "message": "Invalid format"}
            ]
        ),
        "not_found": NotFoundError(
            message="Requested resource not found",
            resource_type="Resource",
            resource_id="123"
        ),
        "bad_request": BadRequestError(
            message="Invalid request parameters"
        ),
        "internal": InternalError(
            message="Something went wrong internally",
            reference_id="ref_abc123"
        ),
    }

    if error_type not in error_types:
        raise BadRequestError(
            message=f"Unknown error type: {error_type}",
            details=[{"message": f"Valid types: {', '.join(error_types.keys())}"}]
        )

    raise error_types[error_type]


@router.get("/health-check-demo")
async def health_check_demo():
    """
    Demo health check endpoint

    Returns a success response with health status.
    """
    return {"status": "healthy", "service": "error-demo"}
