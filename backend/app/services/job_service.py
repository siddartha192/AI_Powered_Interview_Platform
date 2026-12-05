from datetime import datetime, timezone

from bson import ObjectId

import app.config.database as database_module

ALLOWED_UPDATE_FIELDS = {
    "title",
    "description",
    "required_skills",
    "experience_min",
    "experience_max",
    "salary_min",
    "salary_max",
    "employment_type",
    "location",
    "application_deadline",
    "status",
}
VALID_JOB_STATUSES = {"open", "closed"}


def get_job_collection():
    """Return the job_posts collection."""
    return database_module.get_database()["job_posts"]


def _is_valid_object_id(value: str) -> bool:
    return isinstance(value, str) and len(value) == 24 and ObjectId.is_valid(value)


def convert_job_data(job_data):
    """Convert a Pydantic model or mapping into a dictionary."""
    if hasattr(job_data, "model_dump"):
        return job_data.model_dump(exclude_unset=True)

    if hasattr(job_data, "dict"):
        return job_data.dict(exclude_unset=True)

    return dict(job_data)


def serialize_job(job):
    """Convert a MongoDB job document for API responses."""
    if not job:
        return None

    serialized = job.copy()
    serialized["_id"] = str(serialized["_id"])
    return serialized


def create_job(job_data, recruiter_id, company_name):
    """Insert a new open job post and return its string ID."""
    job = convert_job_data(job_data)

    # Prevent client data from controlling ownership, timestamps, or initial status.
    for protected_field in ("_id", "recruiter_id", "status", "created_at", "updated_at"):
        job.pop(protected_field, None)

    current_time = datetime.now(timezone.utc)
    job["company_name"] = company_name
    job["recruiter_id"] = recruiter_id
    job["status"] = "open"
    job["created_at"] = current_time
    job["updated_at"] = current_time

    result = get_job_collection().insert_one(job)
    return str(result.inserted_id)


def get_open_jobs():
    """Return all open job posts ordered by newest first."""
    jobs = get_job_collection().find({"status": "open"}).sort("created_at", -1)
    return [serialize_job(job) for job in jobs]


def get_recruiter_jobs(recruiter_id):
    """Return all job posts owned by a given recruiter."""
    jobs = get_job_collection().find({"recruiter_id": recruiter_id}).sort("created_at", -1)
    return [serialize_job(job) for job in jobs]


def get_job_by_id(job_id):
    """Return a single job post by ID, or None if invalid/not found."""
    if not _is_valid_object_id(job_id):
        return None

    job = get_job_collection().find_one({"_id": ObjectId(job_id)})
    return serialize_job(job)


def update_job(job_id, recruiter_id, update_data):
    """Update allowed fields on a recruiter-owned job post."""
    if not _is_valid_object_id(job_id):
        return None

    raw_updates = convert_job_data(update_data)
    updates = {
        key: value
        for key, value in raw_updates.items()
        if key in ALLOWED_UPDATE_FIELDS and value is not None
    }

    if not updates:
        return None

    if "status" in updates and updates["status"] not in VALID_JOB_STATUSES:
        raise ValueError("Invalid job status")

    collection = get_job_collection()
    oid = ObjectId(job_id)

    existing_job = collection.find_one({"_id": oid, "recruiter_id": recruiter_id})
    if not existing_job:
        return None

    final_experience_min = updates.get("experience_min", existing_job.get("experience_min", 0))
    final_experience_max = updates.get("experience_max", existing_job.get("experience_max"))
    if final_experience_max is not None and final_experience_max < final_experience_min:
        raise ValueError("Invalid experience range")

    final_salary_min = updates.get("salary_min", existing_job.get("salary_min"))
    final_salary_max = updates.get("salary_max", existing_job.get("salary_max"))
    if (
        final_salary_min is not None
        and final_salary_max is not None
        and final_salary_max < final_salary_min
    ):
        raise ValueError("Invalid salary range")

    updates["updated_at"] = datetime.now(timezone.utc)

    result = collection.update_one(
        {"_id": oid, "recruiter_id": recruiter_id},
        {"$set": updates},
    )
    if result.matched_count == 0:
        return None

    updated_job = collection.find_one({"_id": oid, "recruiter_id": recruiter_id})
    return serialize_job(updated_job)