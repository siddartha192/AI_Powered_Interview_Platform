import logging

logger = logging.getLogger(__name__)

from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import (
    get_current_user,
    require_verified_recruiter
)

from app.schemas.job_application import (
    JobApplicationCreate,
    JobApplicationStatusUpdate
)

from app.services.job_application_service import (
    apply_for_job,
    get_candidate_applications,
    get_recruiter_applications,
    update_application_status
)

from app.services.notification_service import (
    create_notification
)

from app.services.job_service import get_job_by_id

from app.services.recruiter_service import (
    get_recruiter_profile
)

import app.config.database as database_module

router = APIRouter(
    prefix="/applications",
    tags=["Job Applications"]
)


@router.post("/")
def submit_application(
    request: JobApplicationCreate,
    current_user: dict = Depends(get_current_user)
):

    if current_user.get("role") != "candidate":
        raise HTTPException(
            status_code=403,
            detail="Candidate access required"
        )

    job = get_job_by_id(request.job_id)

    if not job or job.get("status") != "open":
        raise HTTPException(
            status_code=404,
            detail="Open job not found"
        )

    # Confirm the resume belongs to this candidate.
    if not request.resume_id:
        raise HTTPException(
            status_code=400,
            detail="Resume ID is required"
        )

    from bson import ObjectId

    if not ObjectId.is_valid(request.resume_id):
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    resume = database_module.database["resumes"].find_one({
        "_id": ObjectId(request.resume_id),
        "user_id": str(current_user["_id"])
    })

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    try:
        application_id = apply_for_job(
        str(current_user["_id"]),
        request,
        job["recruiter_id"]
    )


        # Notify the candidate.
        try:
            create_notification(
                user_id=str(current_user["_id"]),
                notification_type="application_submitted",
                title="Application Submitted",
                message="Your application has been submitted successfully.",
                related_id=application_id
            )
        except Exception:
            logger.exception("Failed to notify candidate about application")

            # Notify the recruiter who owns the job.
        try:
            create_notification(
                user_id=job["recruiter_id"],
                notification_type="new_application",
                title="New Job Application",
                message=f"A candidate applied for {job['title']}.",
                related_id=application_id
            )
        except Exception:
            logger.exception("Failed to notify candidate about application")

            return {
                "message": "Application submitted successfully",
                "application_id": application_id
            }

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@router.get("/my")
def read_my_applications(
    current_user: dict = Depends(get_current_user)
):

    if current_user.get("role") != "candidate":
        raise HTTPException(
            status_code=403,
            detail="Candidate access required"
        )

    return get_candidate_applications(
        str(current_user["_id"])
    )


@router.get("/job/{job_id}")
def read_job_applications(
    job_id: str,
    current_user: dict = Depends(require_verified_recruiter)
):
    job = get_job_by_id(job_id)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    if job["recruiter_id"] != str(current_user["_id"]):
        raise HTTPException(
            status_code=403,
            detail="You cannot view applications for this job"
        )

    return get_recruiter_applications(
        job_id,
        str(current_user["_id"])
    )

@router.patch("/{application_id}/status")
def change_application_status(
    application_id: str,
    request: JobApplicationStatusUpdate,
    current_user: dict = Depends(get_current_user)
):

    if current_user.get("role") != "recruiter":
        raise HTTPException(
            status_code=403,
            detail="Recruiter access required"
        )

    from bson import ObjectId

    if not ObjectId.is_valid(application_id):
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    application = database_module.database[
        "job_applications"
    ].find_one({
        "_id": ObjectId(application_id)
    })

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    job = get_job_by_id(application["job_id"])

    if not job or job["recruiter_id"] != str(current_user["_id"]):
        raise HTTPException(
            status_code=403,
            detail="You cannot update this application"
        )

    profile = get_recruiter_profile(
        str(current_user["_id"])
    )

    if not profile or profile.get("verification_status") != "verified":
        raise HTTPException(
            status_code=403,
            detail="Verified recruiter access required"
        )

    try:
        updated = update_application_status(
        application_id,
        str(current_user["_id"]),
        request.status,
        request.recruiter_notes
    )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Application not found"
        )

    # Notify candidate about application status change
    try:
        create_notification(
            user_id=application["candidate_id"],
            notification_type="application_status_updated",
            title="Application Status Updated",
            message=f"Your application status is now: {request.status}.",
            related_id=application_id
        )
    except Exception:
        logger.exception("Failed to notify candidate about application")

    return {
        "message": "Application status updated successfully"
    }

