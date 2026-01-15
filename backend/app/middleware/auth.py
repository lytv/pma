"""Authentication dependencies for route protection."""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from jose import JWTError

from backend.database.config import get_db
from backend.models.user import User
from backend.app.core.security import decode_token
from backend.app.services.auth_service import get_auth_service


# HTTP Bearer token security scheme
security = HTTPBearer(auto_error=True)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Dependency to get current authenticated user from JWT token.

    Args:
        credentials: HTTP Bearer credentials from Authorization header
        db: Database session

    Returns:
        User: The authenticated user

    Raises:
        HTTPException: If token is invalid or user not found
    """
    try:
        token = credentials.credentials
        payload = decode_token(token)

        if payload.get("type") != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
                headers={"WWW-Authenticate": "Bearer"}
            )

        user_id = int(payload.get("sub"))
        email = payload.get("email")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
                headers={"WWW-Authenticate": "Bearer"}
            )

        # Get user from database
        auth_service = get_auth_service(db)
        user = auth_service.get_user_by_id(user_id)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"}
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is deactivated",
                headers={"WWW-Authenticate": "Bearer"}
            )

        return user

    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"}
        )


def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        HTTPBearer(auto_error=False)
    ),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Dependency to get current user if authenticated, else None.

    Args:
        credentials: Optional HTTP Bearer credentials
        db: Database session

    Returns:
        User or None: The authenticated user or None
    """
    if credentials is None:
        return None

    try:
        return get_current_user(credentials, db)
    except HTTPException:
        return None


def get_superuser(
    current_user: User = Depends(get_current_user),
) -> User:
    """Dependency to ensure current user is a superuser.

    Args:
        current_user: The authenticated user from get_current_user

    Returns:
        User: The superuser

    Raises:
        HTTPException: If user is not a superuser
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user


class RateLimiter:
    """Simple rate limiter for authentication endpoints."""

    def __init__(self, max_requests: int = 5, window_seconds: int = 60):
        """Initialize rate limiter.

        Args:
            max_requests: Maximum requests per window
            window_seconds: Time window in seconds
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.attempts = {}

    def check_rate_limit(self, identifier: str) -> bool:
        """Check if identifier is rate limited.

        Args:
            identifier: Unique identifier (e.g., IP or email)

        Returns:
            bool: True if not rate limited, False if rate limited
        """
        import time

        now = time.time()
        window_start = now - self.window_seconds

        # Clean old attempts
        self.attempts = {
            k: v for k, v in self.attempts.items()
            if v[-1] > window_start
        }

        # Get attempts for this identifier
        if identifier not in self.attempts:
            self.attempts[identifier] = []

        # Remove attempts outside window
        self.attempts[identifier] = [
            t for t in self.attempts[identifier]
            if t > window_start
        ]

        # Check if under limit
        if len(self.attempts[identifier]) < self.max_requests:
            self.attempts[identifier].append(now)
            return True

        return False


# Rate limiter for login attempts
login_rate_limiter = RateLimiter(max_requests=5, window_seconds=60)
