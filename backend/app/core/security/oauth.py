"""OAuth 2.0 authentication providers (Google, GitHub, Microsoft)."""
import secrets
from typing import Optional
from urllib.parse import urlencode
import httpx
from backend.app.core.config import settings


class OAuthProvider:
    """Base class for OAuth 2.0 providers."""

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
        authorization_url: str,
        token_url: str,
        user_info_url: str,
        scope: str
    ):
        """Initialize OAuth provider.

        Args:
            client_id: OAuth client ID
            client_secret: OAuth client secret
            redirect_uri: Callback URL after authorization
            authorization_url: OAuth authorization endpoint
            token_url: OAuth token endpoint
            user_info_url: User info endpoint
            scope: Space-separated OAuth scopes
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.authorization_url = authorization_url
        self.token_url = token_url
        self.user_info_url = user_info_url
        self.scope = scope

    def get_authorization_url(self, state: str) -> str:
        """Generate authorization URL for OAuth login.

        Args:
            state: Random state string for CSRF protection

        Returns:
            str: The authorization URL to redirect the user to
        """
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": self.scope,
            "state": state
        }
        return f"{self.authorization_url}?{urlencode(params)}"

    async def exchange_code_for_token(self, code: str) -> dict:
        """Exchange authorization code for access token.

        Args:
            code: The authorization code from callback

        Returns:
            dict: Token response from OAuth provider
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.token_url,
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "code": code,
                    "grant_type": "authorization_code",
                    "redirect_uri": self.redirect_uri
                },
                headers={"Accept": "application/json"}
            )
            response.raise_for_status()
            return response.json()

    async def get_user_info(self, access_token: str) -> dict:
        """Fetch user information from OAuth provider.

        Args:
            access_token: The OAuth access token

        Returns:
            dict: User profile information
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                self.user_info_url,
                headers={"Authorization": f"Bearer {access_token}"}
            )
            response.raise_for_status()
            return response.json()


class GoogleOAuthProvider(OAuthProvider):
    """Google OAuth 2.0 provider."""

    def __init__(self):
        """Initialize Google OAuth provider."""
        super().__init__(
            client_id=settings.GOOGLE_CLIENT_ID or "",
            client_secret=settings.GOOGLE_CLIENT_SECRET or "",
            redirect_uri=settings.GOOGLE_REDIRECT_URI or "",
            authorization_url="https://accounts.google.com/o/oauth2/v2/auth",
            token_url="https://oauth2.googleapis.com/token",
            user_info_url="https://www.googleapis.com/oauth2/v2/userinfo",
            scope="openid email profile"
        )


class GitHubOAuthProvider(OAuthProvider):
    """GitHub OAuth 2.0 provider."""

    def __init__(self):
        """Initialize GitHub OAuth provider."""
        super().__init__(
            client_id=settings.GITHUB_CLIENT_ID or "",
            client_secret=settings.GITHUB_CLIENT_SECRET or "",
            redirect_uri=settings.GITHUB_REDIRECT_URI or "",
            authorization_url="https://github.com/login/oauth/authorize",
            token_url="https://github.com/login/oauth/access_token",
            user_info_url="https://api.github.com/user",
            scope="read:user user:email"
        )

    async def get_user_info(self, access_token: str) -> dict:
        """Fetch user information from GitHub API.

        Args:
            access_token: The OAuth access token

        Returns:
            dict: User profile information
        """
        async with httpx.AsyncClient() as client:
            # Get user info
            user_response = await client.get(
                self.user_info_url,
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/vnd.github.v3+json"
                }
            )
            user_response.raise_for_status()
            user_data = user_response.json()

            # Get user emails
            email_response = await client.get(
                "https://api.github.com/user/emails",
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/vnd.github.v3+json"
                }
            )
            email_response.raise_for_status()
            emails = email_response.json()

            # Find primary verified email
            primary_email = None
            for email in emails:
                if email.get("primary") and email.get("verified"):
                    primary_email = email.get("email")
                    break

            if primary_email:
                user_data["email"] = primary_email

            return user_data


class MicrosoftOAuthProvider(OAuthProvider):
    """Microsoft OAuth 2.0 provider (Azure AD)."""

    def __init__(self):
        """Initialize Microsoft OAuth provider."""
        super().__init__(
            client_id=settings.MICROSOFT_CLIENT_ID or "",
            client_secret=settings.MICROSOFT_CLIENT_SECRET or "",
            redirect_uri=settings.MICROSOFT_REDIRECT_URI or "",
            authorization_url="https://login.microsoftonline.com/common/oauth2/v2.0/authorize",
            token_url="https://login.microsoftonline.com/common/oauth2/v2.0/token",
            user_info_url="https://graph.microsoft.com/v1.0/me",
            scope="openid email profile"
        )


# OAuth provider instances
google_oauth = GoogleOAuthProvider()
github_oauth = GitHubOAuthProvider()
microsoft_oauth = MicrosoftOAuthProvider()


def generate_oauth_state() -> str:
    """Generate a random state string for OAuth CSRF protection.

    Returns:
        str: A random state string
    """
    return secrets.token_urlsafe(32)


async def handle_oauth_callback(
    provider: str,
    code: str,
    state: str
) -> dict:
    """Handle OAuth callback and exchange code for tokens.

    Args:
        provider: The OAuth provider name (google, github, microsoft)
        code: The authorization code from callback
        state: The state parameter for CSRF validation

    Returns:
        dict: User information from OAuth provider
    """
    providers = {
        "google": google_oauth,
        "github": github_oauth,
        "microsoft": microsoft_oauth
    }

    if provider not in providers:
        raise ValueError(f"Unknown OAuth provider: {provider}")

    oauth_provider = providers[provider]
    token_data = await oauth_provider.exchange_code_for_token(code)
    user_info = await oauth_provider.get_user_info(token_data["access_token"])

    return {
        "user_info": user_info,
        "access_token": token_data["access_token"],
        "refresh_token": token_data.get("refresh_token"),
        "expires_in": token_data.get("expires_in")
    }
