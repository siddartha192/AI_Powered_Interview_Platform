
from fastapi import APIRouter, Depends, HTTPException, Query

from app.utils.security import (
    get_current_user,
    require_role,
    require_verified_recruiter
)

from app.schemas.job import JobCreate, JobUpdate
from app.config.database import get_database

from app.services.recruiter_service import get_recruiter_profile

from app.services.job_service import (
    create_job,
    get_open_jobs,
    get_job_by_id,
    get_recruiter_jobs,
    get_recommended_jobs_for_candidate,
    update_job,
    add_candidate_eligibility
)


router = APIRouter(
    prefix="/jobs",
    tags=["Job Management"]
)


@router.post("/")
def create_new_job(
    request: JobCreate,
    current_user: dict = Depends(require_verified_recruiter)
):
    profile = get_recruiter_profile(str(current_user["_id"]))

    if not profile:
        raise HTTPException(
            status_code=403,
            detail="Complete recruiter profile first"
        )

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

    try:
        job_id = create_job(request, str(current_user["_id"]), profile["company_name"])
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return {
        "message": "Job created successfully",
        "job_id": job_id
    }


@router.get("/")
def list_open_jobs(
    current_user: dict = Depends(get_current_user)
):
    jobs = get_open_jobs()
    if current_user.get("role") == "candidate":
        profile = get_database()["candidate_profiles"].find_one({"user_id": str(current_user["_id"])}) or {}
        return [add_candidate_eligibility(job, profile) for job in jobs]
    return jobs


@router.get("/my")
def list_my_jobs(
    current_user: dict = Depends(require_verified_recruiter)
):
    return get_recruiter_jobs(str(current_user["_id"]))


@router.get("/recommendations")
def list_recommended_jobs(
    limit: int = Query(default=20, ge=1, le=50),
    current_user: dict = Depends(require_role("candidate"))
):
    recommendations = get_recommended_jobs_for_candidate(
        str(current_user["_id"]),
        limit=limit,
    )
    return {
        "total": len(recommendations),
        "recommendations": recommendations,
    }


@router.get("/{job_id}/eligibility")
def check_my_job_eligibility(job_id: str, current_user: dict = Depends(require_role("candidate"))):
    job = get_job_by_id(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    profile = get_database()["candidate_profiles"].find_one({"user_id": str(current_user["_id"])}) or {}
    return add_candidate_eligibility(job, profile)["eligibility"]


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

    if current_user.get("role") == "candidate":
        profile = get_database()["candidate_profiles"].find_one({"user_id": str(current_user["_id"])}) or {}
        return add_candidate_eligibility(job, profile)
    return job


@router.put("/{job_id}")
def edit_job(
    job_id: str,
    request: JobUpdate,
    current_user: dict = Depends(require_verified_recruiter)
):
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
