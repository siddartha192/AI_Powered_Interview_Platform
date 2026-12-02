from datetime import datetime, timezone

from bson import ObjectId

import app.config.database as database_module


def get_job_collection():

    return database_module.database["job_posts"]


def serialize_job(job):

    if not job:
        return None

    job["_id"] = str(job["_id"])

    return job


def create_job(recruiter_id, job_data):

    job = {

        "recruiter_id": recruiter_id,

        "title": job_data.title,

        "company_name": job_data.company_name,

        "description": job_data.description,

        "required_skills": job_data.required_skills,

        "experience_required": job_data.experience_required,

        "location": job_data.location,

        "job_type": job_data.job_type,

        "status": "open",

        "created_at": datetime.now(timezone.utc),

        "updated_at": datetime.now(timezone.utc)

    }

    result = get_job_collection().insert_one(job)

    job["_id"] = str(result.inserted_id)

    return job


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

    allowed_fields = {

        "title",
        "company_name",
        "description",
        "required_skills",
        "experience_required",
        "location",
        "job_type",
        "status"

    }

    updates = {

        key: value

        for key, value in update_data.items()

        if key in allowed_fields and value is not None

    }

    if not updates:
        return None

    if "status" in updates and updates["status"] not in [
        "open", "closed"
    ]:
        return None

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