"""API dependencies for authentication and database access."""
from typing import Optional
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database.config import get_db
from backend.app.core.config import settings


# Simple dependency for getting current user (to be implemented with proper auth)
async def get_current_user(
    db: Session = Depends(get_db),
) -> dict:
    """Get current authenticated user.

    This is a placeholder implementation. In production, this would:
    1. Extract JWT token from Authorization header
    2. Validate the token
    3. Retrieve user from database
    4. Return user object

    For now, returns a mock user for development.
    """
    # TODO: Implement proper JWT authentication
    return {
        "id": 1,
        "email": "user@example.com",
        "name": "Test User",
        "is_active": True,
    }


async def get_optional_user(
    db: Session = Depends(get_db),
) -> Optional[dict]:
    """Get current user if authenticated, None otherwise."""
    try:
        return await get_current_user(db)
    except HTTPException:
        return None
