"""Authentication service for user management."""
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
from backend.models.user import User
from backend.app.core.security import (
    get_password_hash,
    verify_password,
    create_tokens_for_user
)
from backend.app.schemas.auth import (
    UserCreate,
    OAuthUserCreate
)


class AuthService:
    """Service class for authentication operations."""

    def __init__(self, db: Session):
        """Initialize auth service with database session.

        Args:
            db: SQLAlchemy database session
        """
        self.db = db

    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email address.

        Args:
            email: The user's email address

        Returns:
            User or None: The user if found
        """
        return self.db.query(User).filter(User.email == email).first()

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID.

        Args:
            user_id: The user's ID

        Returns:
            User or None: The user if found
        """
        return self.db.query(User).filter(User.id == user_id).first()

    def create_user(self, user_data: UserCreate) -> User:
        """Create a new user.

        Args:
            user_data: User registration data

        Returns:
            User: The created user

        Raises:
            ValueError: If email already exists
        """
        # Check if user already exists
        existing_user = self.get_user_by_email(user_data.email)
        if existing_user:
            raise ValueError("Email already registered")

        # Create new user
        user = User(
            email=user_data.email,
            name=user_data.name,
            hashed_password=get_password_hash(user_data.password)
        )

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user

    def authenticate_user(
        self,
        email: str,
        password: str
    ) -> Optional[User]:
        """Authenticate user with email and password.

        Args:
            email: User's email address
            password: User's password

        Returns:
            User or None: The authenticated user or None if failed
        """
        user = self.get_user_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    def login_user(self, email: str, password: str) -> dict:
        """Login user and return tokens.

        Args:
            email: User's email address
            password: User's password

        Returns:
            dict: Login response with tokens and user info

        Raises:
            ValueError: If authentication fails
        """
        user = self.authenticate_user(email, password)
        if not user:
            raise ValueError("Invalid email or password")

        # Update last login
        user.last_login_at = datetime.utcnow()
        self.db.commit()

        # Create tokens
        tokens = create_tokens_for_user(user.id, user.email)

        return {
            "user": user,
            **tokens
        }

    def create_oauth_user(self, oauth_data: OAuthUserCreate) -> User:
        """Create or get user from OAuth provider.

        Args:
            oauth_data: OAuth user data

        Returns:
            User: The created or retrieved user
        """
        # Check if user already exists
        user = self.get_user_by_email(oauth_data.email)
        if user:
            # Update avatar if provided
            if oauth_data.avatar_url and not user.avatar_url:
                user.avatar_url = oauth_data.avatar_url
                self.db.commit()
            return user

        # Create new OAuth user
        user = User(
            email=oauth_data.email,
            name=oauth_data.name,
            hashed_password=get_password_hash(
                f"oauth_{oauth_data.provider}_{oauth_data.provider_id}"
            ),  # Random password for OAuth users
            avatar_url=oauth_data.avatar_url
        )

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user

    def refresh_access_token(self, refresh_token: str) -> dict:
        """Refresh access token using refresh token.

        Args:
            refresh_token: The refresh token

        Returns:
            dict: New tokens

        Raises:
            ValueError: If token is invalid
        """
        from backend.app.core.security import decode_token

        try:
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                raise ValueError("Invalid token type")

            user_id = int(payload.get("sub"))
            email = payload.get("email")

            user = self.get_user_by_id(user_id)
            if not user:
                raise ValueError("User not found")

            # Create new tokens
            tokens = create_tokens_for_user(user.id, user.email)
            return tokens

        except Exception as e:
            raise ValueError(f"Invalid refresh token: {str(e)}")

    def change_password(
        self,
        user_id: int,
        current_password: str,
        new_password: str
    ) -> bool:
        """Change user's password.

        Args:
            user_id: The user's ID
            current_password: Current password
            new_password: New password

        Returns:
            bool: True if password changed successfully

        Raises:
            ValueError: If current password is wrong
        """
        user = self.get_user_by_id(user_id)
        if not user:
            raise ValueError("User not found")

        if not verify_password(current_password, user.hashed_password):
            raise ValueError("Current password is incorrect")

        user.hashed_password = get_password_hash(new_password)
        self.db.commit()

        return True

    def deactivate_user(self, user_id: int) -> bool:
        """Deactivate user account.

        Args:
            user_id: The user's ID

        Returns:
            bool: True if deactivated successfully
        """
        user = self.get_user_by_id(user_id)
        if not user:
            raise ValueError("User not found")

        user.is_active = False
        self.db.commit()

        return True


def get_auth_service(db: Session) -> AuthService:
    """Get auth service instance.

    Args:
        db: Database session

    Returns:
        AuthService: Auth service instance
    """
    return AuthService(db)
