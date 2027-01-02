
from datetime import datetime, timezone

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from app.config.database import get_database


ALLOWED_APPLICATION_STATUSES = {
    "applied",
    "under_review",
    "shortlisted",
    "rejected",
    "interview_scheduled",
    "hired"
}


def get_application_collection():

    return get_database()["job_applications"]


def apply_for_job(
    candidate_id,
    request_data,
    recruiter_id,
    eligibility=None
):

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
        "eligibility_snapshot": eligibility,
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
        "candidate_id": application.get("candidate_id"),
        "recruiter_id": application.get("recruiter_id"),
        "job_id": application.get("job_id"),
        "resume_id": application.get("resume_id"),
        "cover_letter": application.get("cover_letter"),
        "status": application.get("status", "applied"),
        "recruiter_notes": application.get("recruiter_notes"),
        "eligibility_snapshot": application.get("eligibility_snapshot"),
        "applied_at": application.get("applied_at"),
        "updated_at": application.get("updated_at")
    }


def get_candidate_applications(candidate_id):
    database = get_database()
    applications = list(
        get_application_collection().find({
            "candidate_id": candidate_id
        }).sort("applied_at", -1)
    )

    job_oids = [
        ObjectId(app["job_id"])
        for app in applications
        if isinstance(app.get("job_id"), str) and ObjectId.is_valid(app["job_id"])
    ]
    jobs_by_id = {}
    if job_oids:
        for job in database["job_posts"].find({"_id": {"$in": job_oids}}):
            jobs_by_id[str(job["_id"])] = job

    results = []
    for application in applications:
        item = serialize_application(application)
        job = jobs_by_id.get(item.get("job_id"))
        if job:
            item["job_title"] = job.get("title")
            item["company_name"] = job.get("company_name")
            item["location"] = job.get("location")
            item["employment_type"] = job.get("employment_type")
        results.append(item)

    return results


def get_recruiter_applications(
    job_id,
    recruiter_id
):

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

    if status not in ALLOWED_APPLICATION_STATUSES:

        raise ValueError(
            "Invalid application status"
        )

    update_fields = {
        "status": status,
        "updated_at": datetime.now(timezone.utc)
    }

    # Preserve existing notes when no new notes are supplied.
    if recruiter_notes is not None:
        update_fields["recruiter_notes"] = recruiter_notes

    result = get_application_collection().update_one(
        {
            "_id": ObjectId(application_id),
            "recruiter_id": recruiter_id
        },
        {
            "$set": update_fields
        }
    )

    return result.matched_count > 0
