from datetime import date, datetime, timezone

from bson import ObjectId

import app.config.database as database_module
from app.services.job_analysis_service import normalize_skill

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
        data = job_data.model_dump(exclude_unset=True)
    elif hasattr(job_data, "dict"):
        data = job_data.dict(exclude_unset=True)
    else:
        data = dict(job_data)

    deadline = data.get("application_deadline")
    if isinstance(deadline, date) and not isinstance(deadline, datetime):
        data["application_deadline"] = deadline.isoformat()

    return data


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


def _gather_candidate_job_context(database, user_id: str) -> dict:
    """Collect normalized skills, headline, location, and applied job statuses."""
    skills_by_key = {}

    skill_profile = database["candidate_skill_profiles"].find_one({"user_id": user_id}) or {}
    for entry in skill_profile.get("skills", []):
        name = entry.get("skill_name")
        if isinstance(name, str) and name.strip():
            skills_by_key.setdefault(normalize_skill(name), name.strip())

    for resume in database["parsed_resumes"].find({"user_id": user_id}):
        for name in (resume.get("information") or {}).get("skills", []):
            if isinstance(name, str) and name.strip():
                skills_by_key.setdefault(normalize_skill(name), name.strip())

    profile = database["candidate_profiles"].find_one({"user_id": user_id}) or {}
    for name in profile.get("skills", []):
        if isinstance(name, str) and name.strip():
            skills_by_key.setdefault(normalize_skill(name), name.strip())

    applications = {}
    for app in database["job_applications"].find({"candidate_id": user_id}):
        applications[app.get("job_id")] = app.get("status", "applied")

    return {
        "skills_by_key": skills_by_key,
        "headline": (profile.get("headline") or "").lower(),
        "location": (profile.get("location") or "").lower(),
        "experience_count": len(profile.get("experience") or []),
        "applications": applications,
    }


def get_recommended_jobs_for_candidate(user_id: str, limit: int = 20) -> list[dict]:
    """Score and rank open jobs using candidate skills, experience, and location."""
    database = database_module.get_database()
    ctx = _gather_candidate_job_context(database, user_id)
    candidate_keys = set(ctx["skills_by_key"])

    open_jobs = get_open_jobs()
    recommendations = []

    for job in open_jobs:
        required = [s.strip() for s in job.get("required_skills", []) if isinstance(s, str) and s.strip()]
        matched_skills = []
        missing_skills = []
        seen = set()

        for skill in required:
            key = normalize_skill(skill)
            if key in seen:
                continue
            seen.add(key)
            if key in candidate_keys:
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)

        skill_pct = (
            round((len(matched_skills) / len(seen)) * 100, 2)
            if seen else 50.0
        )

        # Role / headline alignment (0 to 100)
        title_lower = (job.get("title") or "").lower()
        headline_words = {w for w in ctx["headline"].split() if len(w) > 2}
        title_words = {w for w in title_lower.split() if len(w) > 2}
        role_score = (
            100.0 if headline_words and headline_words.intersection(title_words)
            else 50.0 if not ctx["headline"]
            else 25.0
        )

        # Location alignment (0 to 100)
        job_location = (job.get("location") or "").lower()
        if "remote" in job_location or not ctx["location"]:
            location_score = 100.0
        elif ctx["location"] in job_location or job_location in ctx["location"]:
            location_score = 100.0
        else:
            location_score = 40.0

        # Experience alignment (0 to 100)
        exp_min = job.get("experience_min") or 0
        est_years = ctx["experience_count"]
        exp_score = 100.0 if est_years >= exp_min or exp_min <= 1 else 60.0

        overall_score = round(
            (skill_pct * 0.70)
            + (role_score * 0.15)
            + (location_score * 0.10)
            + (exp_score * 0.05),
            2,
        )

        reasons = []
        if matched_skills:
            reasons.append(f"Matches {len(matched_skills)} of {len(seen)} required skills")
        elif candidate_keys:
            reasons.append("Build the required skills to improve your fit")
        else:
            reasons.append("Upload & parse a resume or update your profile for personalized skill matching")

        if "remote" in job_location:
            reasons.append("Remote friendly")
        elif ctx["location"] and ctx["location"] in job_location:
            reasons.append("Matches your preferred location")

        job_id = job["_id"]
        app_status = ctx["applications"].get(job_id)

        recommendations.append({
            **job,
            "match_score": overall_score,
            "skill_match_percentage": skill_pct,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "recommendation_reason": " · ".join(reasons),
            "already_applied": job_id in ctx["applications"],
            "application_status": app_status,
        })

    recommendations.sort(
        key=lambda item: (item["match_score"], item["skill_match_percentage"]),
        reverse=True,
    )

    return recommendations[:limit]