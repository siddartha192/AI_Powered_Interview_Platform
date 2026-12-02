from fastapi import APIRouter, Depends, HTTPException, Query

from app.utils.security import get_current_user

from app.services.recruiter_service import (
    get_recruiter_profile
)

from app.services.recruiter_candidate_service import (
    get_recruiter_candidate_data,
    get_filtered_job_applications
)

router = APIRouter(
    prefix="/recruiter/candidates",
    tags=["Recruiter Candidate Management"]
)


def verify_active_recruiter(current_user):

    if current_user.get("role") != "recruiter":
        raise HTTPException(
            status_code=403,
            detail="Recruiter access required"
        )

    profile = get_recruiter_profile(
        str(current_user["_id"])
    )

    if not profile or profile.get("verification_status") != "verified":
        raise HTTPException(
            status_code=403,
            detail="Verified recruiter access required"
        )


@router.get("/job/{job_id}")
def list_job_candidates(
    job_id: str,
    status: str = Query(default=None),
    current_user: dict = Depends(get_current_user)
):

    verify_active_recruiter(current_user)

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
    current_user: dict = Depends(get_current_user)
):

    verify_active_recruiter(current_user)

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