from bson import ObjectId

from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user

from app.services.resume_evaluation_service import (
    evaluate_resume
)


router = APIRouter(
    prefix="/resume-evaluation",
    tags=["Resume Evaluation"]
)


@router.post("/{resume_id}/evaluate")
def evaluate_candidate_resume(
    resume_id: str,
    current_user: dict = Depends(get_current_user)
):

    if not ObjectId.is_valid(resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    user_id = str(current_user["_id"])

    return evaluate_resume(
        user_id,
        resume_id
    )