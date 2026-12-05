
from datetime import datetime, timezone

from bson import ObjectId

import app.config.database as database_module


# Use job_posts consistently throughout the application.
def get_job_collection():
    return database_module.get_database()["job_posts"]


def convert_job_data(job_data):
    """Convert a Pydantic model into a dictionary."""

    if hasattr(job_data, "model_dump"):
        return job_data.model_dump(exclude_unset=True)

    if hasattr(job_data, "dict"):
        return job_data.dict(exclude_unset=True)

    return dict(job_data)


def serialize_job(job):
    if not job:
        return None

    job = job.copy()
    job["_id"] = str(job["_id"])

    return job


def create_job(job_data, recruiter_id, company_name):

    job = convert_job_data(job_data)

    # Prevent client data from controlling ownership or status.
    job.pop("_id", None)
    job.pop("recruiter_id", None)
    job.pop("status", None)
    job.pop("created_at", None)
    job.pop("updated_at", None)

    # The verified recruiter profile supplies the company name.
    job["company_name"] = company_name
    job["recruiter_id"] = recruiter_id

    job["status"] = "open"

    current_time = datetime.now(timezone.utc)

    job["created_at"] = current_time
    job["updated_at"] = current_time

    result = get_job_collection().insert_one(job)

    job["_id"] = str(result.inserted_id)

    return job["_id"]


def get_open_jobs():

    jobs = get_job_collection().find({
        "status": "open"
    }).sort("created_at", -1)

    return [
        serialize_job(job)
        for job in jobs
    ]


def get_recruiter_jobs(recruiter_id):

    jobs = get_job_collection().find({
        "recruiter_id": recruiter_id
    }).sort("created_at", -1)

    return [
        serialize_job(job)
        for job in jobs
    ]


def get_job_by_id(job_id):

    if not ObjectId.is_valid(job_id):
        return None

    job = get_job_collection().find_one({
        "_id": ObjectId(job_id)
    })

    return serialize_job(job)


def update_job(job_id, recruiter_id, update_data):

    if not ObjectId.is_valid(job_id):
        return None

    updates = convert_job_data(update_data)

    allowed_fields = {
        "title",
        "description",
        "required_skills",
        "experience_required",
        "experience_min",
        "experience_max",
        "salary_min",
        "salary_max",
        "location",
        "job_type",
        "status"
    }

    updates = {
        key: value
        for key, value in updates.items()
        if key in allowed_fields and value is not None
    }

    if not updates:
        return None

    if "status" in updates and updates["status"] not in [
        "open",
        "closed"
    ]:
        raise ValueError("Invalid job status")

    if (
        "experience_min" in updates
        and "experience_max" in updates
        and updates["experience_max"] is not None
        and updates["experience_max"] < updates["experience_min"]
    ):
        raise ValueError("Invalid experience range")

    if (
        "salary_min" in updates
        and "salary_max" in updates
        and updates["salary_min"] is not None
        and updates["salary_max"] is not None
        and updates["salary_max"] < updates["salary_min"]
    ):
        raise ValueError("Invalid salary range")

    updates["updated_at"] = datetime.now(timezone.utc)

    result = get_job_collection().update_one(
        {
            "_id": ObjectId(job_id),
            "recruiter_id": recruiter_id
        },
        {
            "$set": updates
        }
    )

    if result.matched_count == 0:
        return None

    job = get_job_collection().find_one({
        "_id": ObjectId(job_id),
        "recruiter_id": recruiter_id
    })

    return serialize_job(job)
