import logging

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException

from app.config.database import get_database
from app.schemas.job_application import (
    JobApplicationCreate,
    JobApplicationStatusUpdate,
)
from app.services.job_application_service import (
    apply_for_job,
    get_candidate_applications,
    get_recruiter_applications,
    update_application_status,
)
from app.services.job_service import get_job_by_id, job_is_available
from app.services.job_eligibility_service import evaluate_job_eligibility
from app.services.notification_service import create_notification
from app.utils.security import get_current_user, require_verified_recruiter

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/applications",
    tags=["Job Applications"],
)


def require_candidate(current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "candidate":
        raise HTTPException(
            status_code=403,
            detail="Candidate access required",
        )
    return current_user


@router.post("/", status_code=201)
def submit_application(
    request: JobApplicationCreate,
    current_user: dict = Depends(require_candidate),
):
    candidate_id = str(current_user["_id"])

    # 1. Validate job.
    job = get_job_by_id(request.job_id)
    if not job_is_available(job):
        raise HTTPException(
            status_code=404,
            detail="Open job not found",
        )

    # 2. Validate resume ID.
    if not ObjectId.is_valid(request.resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID",
        )

    # 3. Verify resume belongs to this candidate.
    database = get_database()
    resume = database["resumes"].find_one({
        "_id": ObjectId(request.resume_id),
        "user_id": candidate_id,
    })
    if resume is None:
        raise HTTPException(
            status_code=404,
            detail="Resume not found",
        )

    # 4. Save an advisory eligibility snapshot, without automatic rejection.
    profile = database["candidate_profiles"].find_one({"user_id": candidate_id}) or {}
    eligibility = evaluate_job_eligibility(job, profile)
    # 4. Create application.
    try:
        application_id = apply_for_job(
            candidate_id,
            request,
            job["recruiter_id"],
            eligibility=eligibility,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        )

    # 5. Notify candidate.
    try:
        create_notification(
            user_id=candidate_id,
            notification_type="application_submitted",
            title="Application Submitted",
            message="Your application has been submitted successfully.",
            related_id=application_id,
        )
    except Exception:
        logger.exception("Failed to notify candidate about application")

    # 6. Notify recruiter.
    try:
        job_title = job.get("title", "the job")
        create_notification(
            user_id=job["recruiter_id"],
            notification_type="new_application",
            title="New Job Application",
            message=f"A candidate applied for {job_title}.",
            related_id=application_id,
        )
    except Exception:
        logger.exception("Failed to notify recruiter about application")

    return {
        "message": "Application submitted successfully",
        "application_id": application_id,
        "eligibility": eligibility,
    }


@router.get("/my")
def read_my_applications(current_user: dict = Depends(require_candidate)):
    return get_candidate_applications(str(current_user["_id"]))


@router.get("/job/{job_id}")
def read_job_applications(
    job_id: str,
    current_user: dict = Depends(require_verified_recruiter),
):
    job = get_job_by_id(job_id)
    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    recruiter_id = str(current_user["_id"])
    if job.get("recruiter_id") != recruiter_id:
        raise HTTPException(
            status_code=403,
            detail="You cannot view applications for this job",
        )

    return get_recruiter_applications(job_id, recruiter_id)


@router.patch("/{application_id}/status")
def change_application_status(
    application_id: str,
    request: JobApplicationStatusUpdate,
    current_user: dict = Depends(require_verified_recruiter),
):
    if not ObjectId.is_valid(application_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid application ID",
        )

    recruiter_id = str(current_user["_id"])
    database = get_database()

    application = database["job_applications"].find_one({
        "_id": ObjectId(application_id),
    })
    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Application not found",
        )

    if application.get("recruiter_id") != recruiter_id:
        raise HTTPException(
            status_code=403,
            detail="You cannot update this application",
        )

    try:
        updated = update_application_status(
            application_id=application_id,
            recruiter_id=recruiter_id,
            status=request.status,
            recruiter_notes=request.recruiter_notes,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Application not found",
        )

    # Notify candidate about status update.
    try:
        if request.status == "interview_scheduled":
            notification_type = "interview_scheduled"
            title = "Interview Scheduled"
            message = (
                "Your job application has moved to the interview stage. "
                "Please check the platform for interview details."
            )
        else:
            notification_type = "application_status_updated"
            title = "Application Status Updated"
            message = f"Your application status is now: {request.status}."

        create_notification(
            user_id=application["candidate_id"],
            notification_type=notification_type,
            title=title,
            message=message,
            related_id=application_id,
        )
    except Exception:
        logger.exception("Failed to notify candidate about application status")

    return {"message": "Application status updated successfully"}