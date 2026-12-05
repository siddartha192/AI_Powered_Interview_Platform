
from datetime import datetime, timezone

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

import app.config.database as database_module


def get_application_collection():
    return database_module.get_database()["job_applications"]


def apply_for_job(candidate_id, request_data, recruiter_id):

    collection = get_application_collection()

    existing_application = collection.find_one({
        "candidate_id": candidate_id,
        "job_id": request_data.job_id
    })

    if existing_application:
        raise ValueError(
            "You have already applied for this job"
        )

    current_time = datetime.now(timezone.utc)

    application = {
        "candidate_id": candidate_id,
        "recruiter_id": recruiter_id,
        "job_id": request_data.job_id,
        "resume_id": request_data.resume_id,
        "cover_letter": request_data.cover_letter,
        "status": "applied",
        "recruiter_notes": None,
        "applied_at": current_time,
        "updated_at": current_time
    }

    try:
        result = collection.insert_one(application)

    except DuplicateKeyError:
        raise ValueError(
            "You have already applied for this job"
        )

    return str(result.inserted_id)


def serialize_application(application):

    return {
        "id": str(application["_id"]),
        "candidate_id": application["candidate_id"],
        "recruiter_id": application.get("recruiter_id"),
        "job_id": application["job_id"],
        "resume_id": application["resume_id"],
        "cover_letter": application.get("cover_letter"),
        "status": application["status"],
        "recruiter_notes": application.get("recruiter_notes"),
        "applied_at": application["applied_at"],
        "updated_at": application["updated_at"]
    }


def get_candidate_applications(candidate_id):

    applications = get_application_collection().find({
        "candidate_id": candidate_id
    }).sort("applied_at", -1)

    return [
        serialize_application(application)
        for application in applications
    ]


def get_recruiter_applications(job_id, recruiter_id):

    applications = get_application_collection().find({
        "job_id": job_id,
        "recruiter_id": recruiter_id
    }).sort("applied_at", -1)

    return [
        serialize_application(application)
        for application in applications
    ]


def update_application_status(
    application_id,
    recruiter_id,
    status,
    recruiter_notes=None
):

    if not ObjectId.is_valid(application_id):
        return False

    allowed_statuses = [
        "applied",
        "under_review",
        "shortlisted",
        "rejected",
        "interview_scheduled",
        "hired"
    ]

    if status not in allowed_statuses:
        raise ValueError("Invalid application status")

    result = get_application_collection().update_one(
        {
            "_id": ObjectId(application_id),
            "recruiter_id": recruiter_id
        },
        {
            "$set": {
                "status": status,
                "recruiter_notes": recruiter_notes,
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return result.matched_count > 0
