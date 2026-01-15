"""API endpoint tests."""
import pytest


@pytest.mark.asyncio
async def test_health_check(client):
    """Test health check endpoint."""
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "timestamp" in data


@pytest.mark.asyncio
async def test_readiness_check(client):
    """Test readiness check endpoint."""
    response = await client.get("/api/v1/ready")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready"


@pytest.mark.asyncio
async def test_version_info(client):
    """Test version info endpoint."""
    response = await client.get("/api/v1/version")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "PM Agent Backend"
    assert data["version"] == "1.0.0"
    assert data["framework"] == "FastAPI"


@pytest.mark.asyncio
async def test_root_endpoint(client):
    """Test root endpoint."""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "PM Agent"
    assert data["version"] == "1.0.0"


@pytest.mark.asyncio
async def test_generate_user_story(client, sample_user_story_request):
    """Test user story generation endpoint."""
    response = await client.post(
        "/api/v1/stories/generate",
        json=sample_user_story_request
    )
    assert response.status_code == 200
    data = response.json()
    assert "user_story" in data
    assert "acceptance_criteria" in data
    assert "priority" in data
    assert "estimated_effort" in data


@pytest.mark.asyncio
async def test_prioritize_features(client, sample_feature_request):
    """Test feature prioritization endpoint."""
    response = await client.post(
        "/api/v1/features/prioritize",
        json=sample_feature_request
    )
    assert response.status_code == 200
    data = response.json()
    assert "ranked_features" in data
    assert "framework_used" in data
    assert "total_features" in data
    assert len(data["ranked_features"]) == 3


@pytest.mark.asyncio
async def test_get_story_templates(client):
    """Test story templates endpoint."""
    response = await client.get("/api/v1/stories/templates")
    assert response.status_code == 200
    data = response.json()
    assert "templates" in data
    assert len(data["templates"]) > 0


@pytest.mark.asyncio
async def test_get_feature_frameworks(client):
    """Test feature frameworks endpoint."""
    response = await client.get("/api/v1/features/frameworks")
    assert response.status_code == 200
    data = response.json()
    assert "frameworks" in data
    assert len(data["frameworks"]) == 3
