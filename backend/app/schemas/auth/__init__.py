"""Pydantic schemas for authentication."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    """JWT token response schema.

    Attributes:
        access_token: The JWT access token
        refresh_token: The JWT refresh token
        token_type: The type of token (usually 'bearer')
    """
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Data extracted from JWT token.

    Attributes:
        user_id: The user's ID
        email: The user's email
        token_type: The type of token
    """
    user_id: Optional[int] = None
    email: Optional[str] = None
    token_type: Optional[str] = None


class UserCreate(BaseModel):
    """Schema for user registration.

    Attributes:
        email: User's email address (unique)
        name: User's full name
        password: User's password (min 8 characters)
        confirm_password: Password confirmation (must match password)
    """
    email: EmailStr = Field(..., description="User's email address")
    name: str = Field(
        ...,
        min_length=2,
        max_length=255,
        description="User's full name"
    )
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="User's password (min 8 characters)"
    )
    confirm_password: str = Field(..., description="Password confirmation")

    def validate_passwords_match(self):
        """Validate that password and confirm_password match."""
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


class UserLogin(BaseModel):
    """Schema for user login.

    Attributes:
        email: User's email address
        password: User's password
    """
    email: EmailStr = Field(..., description="User's email address")
    password: str = Field(..., description="User's password")


class UserResponse(BaseModel):
    """Schema for user response (without sensitive data).

    Attributes:
        id: User's unique ID
        email: User's email address
        name: User's full name
        is_active: Whether the user account is active
        is_superuser: Whether the user has admin privileges
        created_at: When the user account was created
        last_login_at: When the user last logged in
        avatar_url: URL to user's avatar image
    """
    id: int
    email: str
    name: str
    is_active: bool = True
    is_superuser: bool = False
    created_at: datetime
    updated_at: datetime
    last_login_at: Optional[datetime] = None
    avatar_url: Optional[str] = None

    class Config:
        from_attributes = True


class UserInDB(UserResponse):
    """Schema for user in database (includes hashed password).

    Attributes:
        hashed_password: The hashed password (for internal use)
    """
    hashed_password: str


class RefreshTokenRequest(BaseModel):
    """Schema for refreshing access token.

    Attributes:
        refresh_token: The refresh token
    """
    refresh_token: str = Field(..., description="The refresh token")


class PasswordResetRequest(BaseModel):
    """Schema for password reset request.

    Attributes:
        email: User's email address
    """
    email: EmailStr = Field(..., description="User's email address")


class PasswordResetConfirm(BaseModel):
    """Schema for password reset confirmation.

    Attributes:
        token: Password reset token
        new_password: New password
        confirm_password: Password confirmation
    """
    token: str = Field(..., description="Password reset token")
    new_password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="New password"
    )
    confirm_password: str = Field(..., description="Password confirmation")

    def validate_passwords_match(self):
        """Validate that password and confirm_password match."""
        if self.new_password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


class ChangePasswordRequest(BaseModel):
    """Schema for changing password (authenticated user).

    Attributes:
        current_password: Current password
        new_password: New password
        confirm_password: Password confirmation
    """
    current_password: str = Field(..., description="Current password")
    new_password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="New password"
    )
    confirm_password: str = Field(..., description="Password confirmation")

    def validate_passwords_match(self):
        """Validate that password and confirm_password match."""
        if self.new_password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self


class MessageResponse(BaseModel):
    """Generic message response schema.

    Attributes:
        message: The response message
    """
    message: str


class OAuthURLResponse(BaseModel):
    """Response schema for OAuth authorization URL.

    Attributes:
        authorization_url: The OAuth authorization URL
        state: The state parameter for CSRF protection
    """
    authorization_url: str
    state: str


class OAuthUserCreate(BaseModel):
    """Schema for creating user from OAuth provider.

    Attributes:
        email: User's email address
        name: User's full name
        avatar_url: URL to user's avatar image
        provider: The OAuth provider name
        provider_id: The user's ID from the OAuth provider
    """
    email: EmailStr
    name: str
    avatar_url: Optional[str] = None
    provider: str
    provider_id: str
