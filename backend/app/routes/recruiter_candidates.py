
from fastapi import APIRouter, Depends, HTTPException, Query

from app.utils.security import require_verified_recruiter

from app.services.recruiter_candidate_service import (
    get_recruiter_candidate_data,
    get_filtered_job_applications
)

router = APIRouter(
    prefix="/recruiter/candidates",
    tags=["Recruiter Candidate Management"]
)


@router.get("/job/{job_id}")
def list_job_candidates(
    job_id: str,
    status: str = Query(default=None),
    current_user: dict = Depends(require_verified_recruiter)
):
    allowed_statuses = [
        "applied",
        "under_review",
        "shortlisted",
        "rejected",
        "interview_scheduled",
        "hired"
    ]

    if status and status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid application status"
        )

    candidates = get_filtered_job_applications(
        job_id,
        str(current_user["_id"]),
        status
    )

    if candidates is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return candidates


@router.get("/application/{application_id}")
def read_candidate_details(
    application_id: str,
    current_user: dict = Depends(require_verified_recruiter)
):
    candidate_data = get_recruiter_candidate_data(
        application_id,
        str(current_user["_id"])
    )

    if not candidate_data:
        raise HTTPException(
            status_code=404,
            detail="Application or candidate not found"
        )

    return candidate_data
