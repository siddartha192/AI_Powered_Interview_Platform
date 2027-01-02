"""Canonical explanation-based recommendations, used by both API routes."""
from math import isfinite
from app.utils.skill_normalization import normalize_skill
from app.services.job_eligibility_service import evaluate_job_eligibility


def calculate_job_match(
    job: dict,
    candidate_skills: dict
):

    required_skills = {}
    for skill in job.get("required_skills") or []:
        if not isinstance(skill, str):
            continue
        skill = skill.strip()
        if not skill:
            continue
        key = normalize_skill(skill)
        if key:
            required_skills.setdefault(key, skill)
    total_required = len(required_skills)
    if total_required == 0:
        return None
    matched_skills = []
    missing_skills = []
    unverified_skills = []
    assessed_count = 0
    total_assessed_score = 0.0
    for key, skill_name in required_skills.items():
        candidate_skill = candidate_skills.get(key)
        if candidate_skill is None:
            missing_skills.append(skill_name)
            continue
        matched_skills.append(skill_name)
        score = candidate_skill.get("score")
        if (
            isinstance(score, bool)
            or not isinstance(score, (int, float))
            or not isfinite(score)
            or not 0 <= score <= 100
        ):
            unverified_skills.append(skill_name)
            continue
        score = max(
            0.0,
            min(100.0, float(score))
        )
        assessed_count += 1
        total_assessed_score += score
    skill_compatibility = (
        len(matched_skills) / total_required
    ) * 100
    demonstrated_readiness = (
        total_assessed_score / total_required
    )
    assessment_coverage = (
        assessed_count / total_required
    ) * 100
    recommendation_score = (
        0.60 * skill_compatibility
        + 0.40 * demonstrated_readiness
    )
    if not matched_skills:
        reason = (
            "No required skills were found in "
            "your current skill profile."
        )
    elif not missing_skills and not unverified_skills:
        reason = (
            "Your profile contains all required skills "
            "with assessment evidence."
        )
    elif not missing_skills:
        reason = (
            "Your profile contains all required skills, "
            "but some skills still need assessment."
        )
    else:
        reason = (
            f"Your profile contains "
            f"{len(matched_skills)} of "
            f"{total_required} required skills."
        )
    preferred = list(dict.fromkeys(
        s.strip() for s in (job.get("preferred_skills") or [])
        if isinstance(s, str) and s.strip()
    ))
    preferred_matched = [s for s in preferred if normalize_skill(s) in candidate_skills]
    return {
        "job_id": str(job["_id"]),
        "preferred_skills": preferred,
        "matched_preferred_skills": preferred_matched,
        "title": job.get("title", "Untitled Job"),
        "company_name": job.get("company_name"),
        "location": job.get("location"),
        "employment_type": job.get("employment_type"),
        "required_skills": list(required_skills.values()),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "unverified_skills": unverified_skills,
        "skill_compatibility": round(
            skill_compatibility, 2
        ),
        "demonstrated_readiness": round(
            demonstrated_readiness, 2
        ),
        "assessment_coverage": round(
            assessment_coverage, 2
        ),
        "recommendation_score": round(
            recommendation_score, 2
        ),
        "recommendation_reason": reason,
    }


def collect_candidate_skills(database, user_id, profile):
    """Use assessed evidence and current stated skills, without rebuilding on GET."""
    result = {}
    stored = database["candidate_skill_profiles"].find_one({"user_id": user_id}) or {}
    for skill in stored.get("skills", []):
        name = skill.get("skill_name")
        score = skill.get("score")
        if (isinstance(name, str) and name.strip() and type(score) in (int, float)
                and isfinite(score) and 0 <= score <= 100):
            result[normalize_skill(name)] = {"skill_name": name, "score": score}

    def add_names(names):
        for name in names or []:
            if isinstance(name, str) and name.strip():
                key = normalize_skill(name)
                if key:
                    result.setdefault(key, {"skill_name": name.strip(), "score": None})
    add_names(profile.get("skills", []))
    for resume in database["parsed_resumes"].find({"user_id": user_id}, {"information.skills": 1}):
        add_names((resume.get("information") or {}).get("skills", []))
    return result


def rank_jobs(jobs, profile, candidate_skills, applications=None, minimum_score=0):
    applications = applications or {}
    recommendations = []
    for job in jobs:
        eligibility = evaluate_job_eligibility(job, profile)
        # Explicit non-matches remain discoverable under All Open Jobs, not recommended.
        if eligibility["status"] == "not_eligible":
            continue
        result = calculate_job_match(job, candidate_skills)
        if result is None or result["recommendation_score"] < minimum_score:
            continue
        job_id = str(job["_id"])
        recommendations.append({
            **job, **result,
            "_id": job_id,
            "eligibility": eligibility,
            "match_score": result["recommendation_score"],
            "skill_match_percentage": result["skill_compatibility"],
            "already_applied": job_id in applications,
            "application_status": applications.get(job_id),
        })
    recommendations.sort(key=lambda item: (
        item["eligibility"]["status"] != "eligible",
        -item["recommendation_score"], -item["assessment_coverage"], item["job_id"],
    ))
    return recommendations


def get_job_recommendations(user_id: str, limit=20, minimum_score=0):
    from app.config.database import get_database
    from app.services.job_service import get_open_jobs
    database = get_database()
    profile = database["candidate_profiles"].find_one({"user_id": user_id}) or {}
    candidate_skills = collect_candidate_skills(database, user_id, profile)
    applications = {str(app["job_id"]): app.get("status", "applied")
                    for app in database["job_applications"].find(
                        {"candidate_id": user_id}, {"job_id": 1, "status": 1})
                    if app.get("job_id")}
    recommendations = rank_jobs(get_open_jobs(), profile, candidate_skills,
                                applications, minimum_score)
    return {"total_recommendations": len(recommendations),
            "total_candidate_skills": len(candidate_skills),
            "recommendations": recommendations[:limit]}
