"""Authentication API endpoints."""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import Any

from backend.database.config import get_db
from backend.app.services.auth_service import get_auth_service, AuthService
from backend.app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_oauth_state
)
from backend.app.core.security.oauth import (
    handle_oauth_callback,
    google_oauth,
    github_oauth,
    microsoft_oauth
)
from backend.app.schemas.auth import (
    UserCreate,
    UserLogin,
    Token,
    RefreshTokenRequest,
    ChangePasswordRequest,
    PasswordResetRequest,
    PasswordResetConfirm,
    MessageResponse,
    OAuthURLResponse,
    UserResponse
)
from backend.models.user import User


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)) -> Any:
    """Register a new user.

    Args:
        user_data: User registration data
        db: Database session

    Returns:
        dict: Registration success message and user info

    Raises:
        HTTPException: If email already exists
    """
    # Validate passwords match
    user_data.validate_passwords_match()

    auth_service = get_auth_service(db)

    try:
        user = auth_service.create_user(user_data)
        # Create tokens for auto-login after registration
        tokens = create_access_token(data={"sub": str(user.id), "email": user.email})
        refresh_token = create_refresh_token(data={"sub": str(user.id), "email": user.email})

        return {
            "message": "User registered successfully",
            "user": UserResponse.model_validate(user),
            "access_token": tokens,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=Token)
async def login(
    credentials: UserLogin,
    db: Session = Depends(get_db)
) -> Any:
    """Login with email and password.

    Args:
        credentials: User login credentials
        db: Database session

    Returns:
        Token: Access and refresh tokens

    Raises:
        HTTPException: If credentials are invalid
    """
    auth_service = get_auth_service(db)

    try:
        result = auth_service.login_user(credentials.email, credentials.password)
        return Token(
            access_token=result["access_token"],
            refresh_token=result["refresh_token"],
            token_type="bearer"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )


@router.post("/refresh", response_model=Token)
async def refresh_token(
    request: RefreshTokenRequest,
    db: Session = Depends(get_db)
) -> Any:
    """Refresh access token using refresh token.

    Args:
        request: Refresh token request
        db: Database session

    Returns:
        Token: New access and refresh tokens

    Raises:
        HTTPException: If refresh token is invalid
    """
    auth_service = get_auth_service(db)

    try:
        tokens = auth_service.refresh_access_token(request.refresh_token)
        return Token(**tokens)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )


@router.post("/logout", response_model=MessageResponse)
async def logout() -> Any:
    """Logout user (client-side token removal).

    Returns:
        MessageResponse: Logout success message
    """
    return MessageResponse(message="Successfully logged out")


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    current_user: User = Depends(get_db),
) -> Any:
    """Get current authenticated user.

    Args:
        current_user: The authenticated user from dependency

    Returns:
        UserResponse: Current user information
    """
    return UserResponse.model_validate(current_user)


@router.put("/password/change", response_model=MessageResponse)
async def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_db),
    db: Session = Depends(get_db)
) -> Any:
    """Change password for authenticated user.

    Args:
        request: Password change request
        current_user: The authenticated user
        db: Database session

    Returns:
        MessageResponse: Success message

    Raises:
        HTTPException: If current password is wrong
    """
    # Validate passwords match
    request.validate_passwords_match()

    auth_service = get_auth_service(db)

    try:
        auth_service.change_password(
            current_user.id,
            request.current_password,
            request.new_password
        )
        return MessageResponse(message="Password changed successfully")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/password/reset", response_model=MessageResponse)
async def request_password_reset(
    request: PasswordResetRequest,
    db: Session = Depends(get_db)
) -> Any:
    """Request password reset email.

    Args:
        request: Password reset request with email
        db: Database session

    Returns:
        MessageResponse: Success message
    """
    # In production, send email with reset link
    # For MVP, just return success
    return MessageResponse(
        message="If an account with that email exists, a password reset link has been sent"
    )


@router.post("/password/reset/confirm", response_model=MessageResponse)
async def confirm_password_reset(
    request: PasswordResetConfirm,
    db: Session = Depends(get_db)
) -> Any:
    """Confirm password reset with token.

    Args:
        request: Password reset confirmation with new password
        db: Database session

    Returns:
        MessageResponse: Success message
    """
    # Validate passwords match
    request.validate_passwords_match()

    # In production, validate reset token and update password
    return MessageResponse(message="Password has been reset successfully")


# OAuth 2.0 Endpoints

@router.get("/oauth/{provider}/authorize", response_model=OAuthURLResponse)
async def oauth_authorize(provider: str) -> Any:
    """Initiate OAuth 2.0 flow for given provider.

    Args:
        provider: OAuth provider name (google, github, microsoft)

    Returns:
        OAuthURLResponse: Authorization URL and state

    Raises:
        HTTPException: If provider is not configured
    """
    providers = {
        "google": google_oauth,
        "github": github_oauth,
        "microsoft": microsoft_oauth
    }

    if provider not in providers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown OAuth provider: {provider}"
        )

    oauth_provider = providers[provider]

    # Check if provider is configured
    if not oauth_provider.client_id or not oauth_provider.client_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"OAuth provider {provider} is not configured"
        )

    state = generate_oauth_state()
    authorization_url = oauth_provider.get_authorization_url(state)

    return OAuthURLResponse(
        authorization_url=authorization_url,
        state=state
    )


@router.get("/oauth/{provider}/callback")
async def oauth_callback(
    provider: str,
    code: str,
    state: str,
    db: Session = Depends(get_db)
) -> Any:
    """Handle OAuth 2.0 callback.

    Args:
        provider: OAuth provider name
        code: Authorization code from OAuth provider
        state: State parameter for CSRF validation
        db: Database session

    Returns:
        dict: Tokens and user info

    Raises:
        HTTPException: If OAuth callback fails
    """
    try:
        # Exchange code for tokens and get user info
        oauth_result = await handle_oauth_callback(provider, code, state)

        user_info = oauth_result["user_info"]

        # Map provider user info to our schema
        oauth_user_data = {
            "email": user_info.get("email"),
            "name": user_info.get("name") or user_info.get("login"),
            "avatar_url": user_info.get("avatar_url"),
            "provider": provider,
            "provider_id": str(user_info.get("id"))
        }

        # Create or get user
        auth_service = get_auth_service(db)
        user = auth_service.create_oauth_user(oauth_user_data)

        # Update last login
        user.last_login_at = datetime.utcnow()
        db.commit()

        # Create tokens
        tokens = create_access_token(data={"sub": str(user.id), "email": user.email})
        refresh_token = create_refresh_token(data={"sub": str(user.id), "email": user.email})

        # In production, redirect to frontend with tokens
        # For API, return tokens directly
        return {
            "message": "OAuth login successful",
            "user": UserResponse.model_validate(user),
            "access_token": tokens,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"OAuth callback failed: {str(e)}"
        )
