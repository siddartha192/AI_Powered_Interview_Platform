from datetime import datetime, timezone

from bson import ObjectId

import app.config.database as database_module


def get_application_collection():

    return database_module.database["job_applications"]


def apply_for_job(candidate_id, request_data):

    database = database_module.database

    if not ObjectId.is_valid(request_data.job_id):
        return None, "Invalid job ID"

    job = database["job_posts"].find_one({

        "_id": ObjectId(request_data.job_id),

        "status": "open"

    })

    if not job:
        return None, "Open job not found"

    # Prevent duplicate applications.
    existing = get_application_collection().find_one({

        "job_id": request_data.job_id,

        "candidate_id": candidate_id

    })

    if existing:
        return None, "You have already applied for this job"

    # Validate an optional resume belongs to this candidate.
    if request_data.resume_id:

        resume = database["parsed_resumes"].find_one({

            "resume_id": request_data.resume_id,

            "user_id": candidate_id

        })

        if not resume:
            return None, "Parsed resume not found for this candidate"

    application = {

        "job_id": request_data.job_id,

        "candidate_id": candidate_id,

        "recruiter_id": job["recruiter_id"],

        "resume_id": request_data.resume_id,

        "status": "applied",

        "applied_at": datetime.now(timezone.utc),

        "updated_at": datetime.now(timezone.utc)

    }

    result = get_application_collection().insert_one(
        application
    )

    application["_id"] = str(result.inserted_id)

    return application, None


def get_candidate_applications(candidate_id):

    applications = get_application_collection().find({

        "candidate_id": candidate_id

    }).sort("applied_at", -1)

    results = []

    for application in applications:

        application["_id"] = str(application["_id"])

        job = database_module.database["job_posts"].find_one({

            "_id": ObjectId(application["job_id"])

        })

        application["job"] = {

            "title": job["title"],
            "company_name": job["company_name"],
            "location": job["location"]

        } if job else None

        results.append(application)

    return results


def get_job_applicants(job_id, recruiter_id):

    database = database_module.database

    if not ObjectId.is_valid(job_id):
        return None

    job = database["job_posts"].find_one({

        "_id": ObjectId(job_id),

        "recruiter_id": recruiter_id

    })

    if not job:
        return None

    applications = get_application_collection().find({

        "job_id": job_id,

        "recruiter_id": recruiter_id

    }).sort("applied_at", -1)

    results = []

    for application in applications:

        application["_id"] = str(application["_id"])

        # Fetch the candidate's basic profile.
        profile = database["candidate_profiles"].find_one({

            "user_id": application["candidate_id"]

        })

        if profile:
            profile["_id"] = str(profile["_id"])

        application["candidate_profile"] = profile

        # Fetch the candidate's skill profile.
        skill_profile = database["candidate_skill_profiles"].find_one({

            "user_id": application["candidate_id"]

        })

        if skill_profile:

            skill_profile["_id"] = str(skill_profile["_id"])

        application["skill_profile"] = skill_profile

        results.append(application)

    return results


def update_application_status(
    application_id,
    recruiter_id,
    new_status
):

    if not ObjectId.is_valid(application_id):
        return None

    allowed_statuses = [
        "applied",
        "under_review",
        "shortlisted",
        "rejected",
        "interview",
        "hired"
    ]

    if new_status not in allowed_statuses:
        return None

    result = get_application_collection().update_one(

        {
            "_id": ObjectId(application_id),

            "recruiter_id": recruiter_id

        },

        {
            "$set": {
                "status": new_status,
                "updated_at": datetime.now(timezone.utc)
            }
        }

    )

    if result.matched_count == 0:
        return None

    application = get_application_collection().find_one({

        "_id": ObjectId(application_id),

        "recruiter_id": recruiter_id

    })

    application["_id"] = str(application["_id"])

    return application