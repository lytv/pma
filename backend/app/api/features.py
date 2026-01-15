"""Feature prioritization endpoints."""
from fastapi import APIRouter
from app.models.schemas import FeatureRequest, FeatureResponse

router = APIRouter()


@router.post("/features/prioritize", response_model=FeatureResponse)
async def prioritize_features(request: FeatureRequest):
    """Prioritize features using specified framework."""
    # Placeholder implementation - will be replaced with actual logic
    ranked_features = []

    for i, feature in enumerate(request.features):
        ranked_features.append({
            **feature,
            "rank": i + 1,
            "score": 100 - (i * 10)  # Placeholder scoring
        })

    return FeatureResponse(
        ranked_features=ranked_features,
        framework_used=request.framework,
        total_features=len(request.features)
    )


@router.get("/features/frameworks")
async def get_available_frameworks():
    """Get available prioritization frameworks."""
    return {
        "frameworks": [
            {
                "name": "RICE",
                "description": "Score features by Reach, Impact, Confidence, and Effort",
                "metrics": ["Reach", "Impact", "Confidence", "Effort"]
            },
            {
                "name": "MoSCoW",
                "description": "Categorize features as Must have, Should have, Could have, Won't have",
                "metrics": ["Priority"]
            },
            {
                "name": "Kano",
                "description": "Classify features into Basic, Performance, and Delighters",
                "metrics": ["Satisfaction", "Performance"]
            }
        ]
    }
