"""User story generation endpoints."""
from fastapi import APIRouter
from app.models.schemas import UserStoryRequest, UserStoryResponse

router = APIRouter()


@router.post("/stories/generate", response_model=UserStoryResponse)
async def generate_user_story(request: UserStoryRequest):
    """Generate a user story from feature description."""
    # Placeholder implementation - will be replaced with actual logic
    user_story = f"As a {request.user_persona or 'user'}, I want to {request.feature_description}"

    return UserStoryResponse(
        user_story=user_story,
        acceptance_criteria=["Criterion 1", "Criterion 2"],
        priority="Medium",
        estimated_effort="3 points"
    )


@router.get("/stories/templates")
async def get_story_templates():
    """Get available user story templates."""
    return {
        "templates": [
            {
                "name": "Standard User Story",
                "format": "As a [user], I want to [action], so that [benefit]",
                "description": "Classic user story format"
            },
            {
                "name": "Value-Based Story",
                "format": "In order to [value], as a [user], I want to [action]",
                "description": "Emphasizes business value"
            }
        ]
    }
