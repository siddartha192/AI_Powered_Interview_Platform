
from bson import ObjectId

import app.config.database as database_module


def get_recruiter_candidate_data(
    application_id,
    recruiter_id
):
    database = database_module.get_database()

    if not ObjectId.is_valid(application_id):
        return None

    application = database["job_applications"].find_one({
        "_id": ObjectId(application_id),
        "recruiter_id": recruiter_id
    })

    if not application:
        return None

    # Confirm ownership using the canonical job collection.
    job_id = application.get("job_id")

    if not ObjectId.is_valid(job_id):
        return None

    job = database["job_posts"].find_one({
        "_id": ObjectId(job_id),
        "recruiter_id": recruiter_id
    })

    if not job:
        return None

    candidate_id = application["candidate_id"]

    if not ObjectId.is_valid(candidate_id):
        return None

    candidate = database["users"].find_one({
        "_id": ObjectId(candidate_id)
    })

    if not candidate:
        return None

    # Retrieve the candidate's resume metadata.
    resume_id = application.get("resume_id")
    resume = None

    if resume_id and ObjectId.is_valid(resume_id):
        resume = database["resumes"].find_one({
            "_id": ObjectId(resume_id),
            "user_id": candidate_id
        })

    # Retrieve parsed resume information.
    parsed_resume = None

    if resume_id:
        parsed_resume = database["parsed_resumes"].find_one({
            "resume_id": resume_id,
            "user_id": candidate_id
        })

    # Retrieve candidate skill profile.
    skill_profile = database["candidate_skill_profiles"].find_one({
        "user_id": candidate_id
    })

    return {
        "application": {
            "id": str(application["_id"]),
            "status": application["status"],
            "applied_at": application["applied_at"],
            "cover_letter": application.get("cover_letter"),
            "eligibility_snapshot": application.get("eligibility_snapshot")
        },

        "job": {
            "id": str(job["_id"]),
            "title": job.get("title"),
            "company_name": job.get("company_name")
        },

        "candidate": {
            "id": str(candidate["_id"]),
            "name": candidate.get("full_name") or candidate.get("name"),
            "email": candidate.get("email")
        },

        "resume": {
            "id": str(resume["_id"]) if resume else None,
            "filename": (
                resume.get("original_filename")
                or resume.get("filename")
                or resume.get("file_name")
                if resume else None
            ),
            "uploaded_at": (
                resume.get("uploaded_at")
                or resume.get("created_at")
                if resume else None
            )
        } if resume else None,

        "parsed_resume": (
            parsed_resume.get("information")
            if parsed_resume else None
        ),

        "skill_profile": (
            {
                "skills": skill_profile.get("skills", []),
                "overall_score": skill_profile.get("overall_score")
            }
            if skill_profile else None
        )
    }


def get_recruiter_application_resume_file(application_id: str, recruiter_id: str):
    database = database_module.get_database()

    if not ObjectId.is_valid(application_id):
        return None

    application = database["job_applications"].find_one({
        "_id": ObjectId(application_id),
        "recruiter_id": recruiter_id,
    })
    if not application:
        return None

    job_id = application.get("job_id")
    if not ObjectId.is_valid(job_id) or not database["job_posts"].find_one({
        "_id": ObjectId(job_id), "recruiter_id": recruiter_id
    }):
        return None
    resume_id = application.get("resume_id")
    if not resume_id or not ObjectId.is_valid(resume_id):
        return None

    return database["resumes"].find_one({
        "_id": ObjectId(resume_id),
        "user_id": application["candidate_id"],
    })


def get_filtered_job_applications(
    job_id,
    recruiter_id,
    status=None
):
    database = database_module.get_database()

    if not ObjectId.is_valid(job_id):
        return None

    job = database["job_posts"].find_one({
        "_id": ObjectId(job_id),
        "recruiter_id": recruiter_id
    })

    if not job:
        return None

    query = {
        "job_id": job_id,
        "recruiter_id": recruiter_id
    }

    if status:
        query["status"] = status

    applications = database["job_applications"].find(
        query
    ).sort("applied_at", -1)

    results = []

    for application in applications:

        candidate_id = application["candidate_id"]

        candidate = None

        if ObjectId.is_valid(candidate_id):
            candidate = database["users"].find_one({
                "_id": ObjectId(candidate_id)
            })

        results.append({
            "application_id": str(application["_id"]),
            "candidate_id": candidate_id,
            "candidate_name": (
                candidate.get("full_name") or candidate.get("name")
                if candidate else None
            ),
            "candidate_email": (
                candidate.get("email")
                if candidate else None
            ),
            "resume_id": application.get("resume_id"),
            "status": application["status"],
            "applied_at": application["applied_at"]
        })

    return results
