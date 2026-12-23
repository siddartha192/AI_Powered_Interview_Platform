from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from app.utils.security import get_current_user

from app.schemas.job_recommendation import (
    JobRecommendationResponse
)

from app.services.job_recommendation_service import (
    get_job_recommendations
)


router = APIRouter(
    prefix="/job-recommendations",
    tags=["Job Recommendations"]
)


def require_candidate(
    current_user: dict = Depends(get_current_user)
):

    if current_user.get("role") != "candidate":

        raise HTTPException(
            status_code=403,
            detail="Candidate access required."
        )

    return current_user


@router.get(
    "/me",
    response_model=JobRecommendationResponse
)
def get_my_recommendations(
    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),
    minimum_score: float = Query(
        default=0,
        ge=0,
        le=100
    ),
    current_user: dict = Depends(require_candidate)
):

    return get_job_recommendations(
        user_id=str(current_user["_id"]),
        limit=limit,
        minimum_score=minimum_score
    )