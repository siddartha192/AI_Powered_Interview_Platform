from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user

from app.schemas.job import (
    JobCreateRequest,
    JobUpdateRequest
)

from app.services.job_service import (
    create_job,
    get_open_jobs,
    get_recruiter_jobs,
    get_job_by_id,
    update_job
)


from app.schemas.application import (
    ApplicationCreateRequest,
    ApplicationStatusRequest
)

from app.services.application_service import (
    apply_for_job,
    get_candidate_applications,
    get_job_applicants,
    update_application_status
)

from app.services.recruiter_dashboard_service import (
    get_recruiter_dashboard
)

router = APIRouter(
    prefix="/jobs",
    tags=["Job Management"]
)


def check_recruiter(user):

    if user.get("role") != "recruiter":

        raise HTTPException(
            status_code=403,
            detail="Recruiter access required"
        )


@router.post("/")
def create_new_job(
    request: JobCreateRequest,
    current_user: dict = Depends(get_current_user)
):

    check_recruiter(current_user)

    job = create_job(
        str(current_user["_id"]),
        request
    )

    return {
        "message": "Job created successfully",
        "job": job
    }


@router.get("/open")
def list_open_jobs(
    current_user: dict = Depends(get_current_user)
):

    jobs = get_open_jobs()

    return {
        "total": len(jobs),
        "jobs": jobs
    }


@router.get("/my-jobs")
def list_my_jobs(
    current_user: dict = Depends(get_current_user)
):

    check_recruiter(current_user)

    jobs = get_recruiter_jobs(
        str(current_user["_id"])
    )

    return {
        "total": len(jobs),
        "jobs": jobs
    }


@router.get("/{job_id}")
def get_job(
    job_id: str,
    current_user: dict = Depends(get_current_user)
):

    job = get_job_by_id(job_id)

    if not job or job["status"] != "open":

        raise HTTPException(
            status_code=404,
            detail="Open job not found"
        )

    return job


@router.put("/{job_id}")
def edit_job(
    job_id: str,
    request: JobUpdateRequest,
    current_user: dict = Depends(get_current_user)
):

    check_recruiter(current_user)

    updated_job = update_job(

        job_id,

        str(current_user["_id"]),

        request.model_dump(exclude_unset=True)

    )

    if not updated_job:

        raise HTTPException(
            status_code=404,
            detail="Job not found or no valid updates supplied"
        )

    return {
        "message": "Job updated successfully",
        "job": updated_job
    }


@router.post("/apply")
def apply_to_job(
    request: ApplicationCreateRequest,
    current_user: dict = Depends(get_current_user)
):

    if current_user.get("role") != "candidate":

        raise HTTPException(
            status_code=403,
            detail="Candidate access required"
        )

    application, error = apply_for_job(

        str(current_user["_id"]),

        request

    )

    if error:

        status_code = (
            409 if "already applied" in error else 404
            if "not found" in error else 400
        )

        raise HTTPException(
            status_code=status_code,
            detail=error
        )

    return {
        "message": "Application submitted successfully",
        "application": application
    }


@router.get("/my-applications")
def my_applications(
    current_user: dict = Depends(get_current_user)
):

    if current_user.get("role") != "candidate":

        raise HTTPException(
            status_code=403,
            detail="Candidate access required"
        )

    applications = get_candidate_applications(
        str(current_user["_id"])
    )

    return {
        "total": len(applications),
        "applications": applications
    }


@router.get("/{job_id}/applicants")
def view_job_applicants(
    job_id: str,
    current_user: dict = Depends(get_current_user)
):

    check_recruiter(current_user)

    applicants = get_job_applicants(

        job_id,

        str(current_user["_id"])

    )

    if applicants is None:

        raise HTTPException(
            status_code=404,
            detail="Job not found or access denied"
        )

    return {
        "total": len(applicants),
        "applicants": applicants
    }


@router.put("/applications/{application_id}/status")
def change_application_status(
    application_id: str,
    request: ApplicationStatusRequest,
    current_user: dict = Depends(get_current_user)
):

    check_recruiter(current_user)

    application = update_application_status(

        application_id,

        str(current_user["_id"]),

        request.status

    )

    if not application:

        raise HTTPException(
            status_code=400,
            detail="Invalid status or application not found"
        )

    return {
        "message": "Application status updated successfully",
        "application": application
    }


@router.get("/recruiter/dashboard")
def recruiter_dashboard(
    current_user: dict = Depends(get_current_user)
):

    check_recruiter(current_user)

    dashboard = get_recruiter_dashboard(
        str(current_user["_id"])
    )

    return dashboard