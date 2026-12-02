from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user
from app.schemas.job import JobCreate, JobUpdate

from app.services.recruiter_service import get_recruiter_profile

from app.services.job_service import (
    create_job,
    get_open_jobs,
    get_job_by_id,
    get_recruiter_jobs,
    update_job,
    serialize_job
)

router = APIRouter(
    prefix="/jobs",
    tags=["Job Management"]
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

    if not profile:
        raise HTTPException(
            status_code=403,
            detail="Complete recruiter profile first"
        )

    if profile.get("verification_status") != "verified":
        raise HTTPException(
            status_code=403,
            detail="Recruiter verification is pending"
        )

    return profile


@router.post("/")
def create_new_job(
    request: JobCreate,
    current_user: dict = Depends(get_current_user)
):

    profile = verify_active_recruiter(current_user)

    if (
        request.experience_max is not None
        and request.experience_max < request.experience_min
    ):
        raise HTTPException(
            status_code=400,
            detail="Maximum experience cannot be less than minimum"
        )

    if (
        request.salary_min is not None
        and request.salary_max is not None
        and request.salary_max < request.salary_min
    ):
        raise HTTPException(
            status_code=400,
            detail="Maximum salary cannot be less than minimum"
        )

    job_id = create_job(
        request,
        str(current_user["_id"]),
        profile["company_name"]
    )

    return {
        "message": "Job created successfully",
        "job_id": job_id
    }


@router.get("/")
def list_open_jobs(
    current_user: dict = Depends(get_current_user)
):
    return get_open_jobs()


@router.get("/my")
def list_my_jobs(
    current_user: dict = Depends(get_current_user)
):

    verify_active_recruiter(current_user)

    return get_recruiter_jobs(
        str(current_user["_id"])
    )


@router.get("/{job_id}")
def read_job(
    job_id: str,
    current_user: dict = Depends(get_current_user)
):

    job = get_job_by_id(job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return serialize_job(job)


@router.put("/{job_id}")
def edit_job(
    job_id: str,
    request: JobUpdate,
    current_user: dict = Depends(get_current_user)
):

    verify_active_recruiter(current_user)

    try:
        updated = update_job(
            job_id,
            str(current_user["_id"]),
            request
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Job not found or no changes made"
        )

    return {"message": "Job updated successfully"}