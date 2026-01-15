"""Pytest configuration and fixtures."""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.fixture
async def client():
    """Create a test client for the FastAPI application."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def sample_user_story_request():
    """Sample user story generation request."""
    return {
        "feature_description": "Implement user authentication with OAuth",
        "context": "Users need secure access to their dashboards",
        "user_persona": "Registered User"
    }


@pytest.fixture
def sample_feature_request():
    """Sample feature prioritization request."""
    return {
        "features": [
            {"name": "User Authentication", "reach": 1000, "impact": 9, "confidence": 0.9, "effort": 5},
            {"name": "Dashboard Analytics", "reach": 500, "impact": 8, "confidence": 0.85, "effort": 8},
            {"name": "Export Reports", "reach": 200, "impact": 6, "confidence": 0.9, "effort": 3}
        ],
        "framework": "RICE"
    }
