from bson import ObjectId

from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user

from app.schemas.resume_analysis import (
    ResumeAnalysisRequest
)

from app.services.resume_analysis_service import (
    analyze_resume
)


router = APIRouter(
    prefix="/resume-analysis",
    tags=["Resume Analysis"]
)


@router.post("/{resume_id}/analyze")
def analyze_candidate_resume(
    resume_id: str,
    analysis_data: ResumeAnalysisRequest,
    current_user: dict = Depends(get_current_user)
):

    if not ObjectId.is_valid(resume_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    user_id = str(current_user["_id"])

    return analyze_resume(
        user_id,
        resume_id,
        analysis_data
    )