from bson import ObjectId

from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user

from app.schemas.job_analysis import (
    JobAnalysisRequest
)

from app.services.job_analysis_service import (
    analyze_candidate_job_fit
)


router = APIRouter(
    prefix="/job-analysis",
    tags=["Job Role Analysis"]
)


@router.post("/{resume_id}/analyze")
def analyze_job_for_candidate(
    resume_id: str,
    job_data: JobAnalysisRequest,
    current_user: dict = Depends(get_current_user)
):

    if not ObjectId.is_valid(resume_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    user_id = str(current_user["_id"])

    return analyze_candidate_job_fit(
        user_id,
        resume_id,
        job_data
    )