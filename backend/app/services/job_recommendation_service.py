from datetime import datetime, timezone
from math import isfinite

from app.config.database import get_database

from app.services.job_analysis_service import normalize_skill

from app.services.skill_profile_service import (
    build_candidate_skill_profile
)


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
    return {
        "job_id": str(job["_id"]),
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


def get_job_recommendations(
    user_id: str,
    limit: int = 20,
    minimum_score: float = 0
):
    database = get_database()
    profile = build_candidate_skill_profile(user_id)
    candidate_skills = {}
    for skill in profile.get("skills", []):
        name = skill.get("skill_name")
        if not isinstance(name, str):
            continue
        key = normalize_skill(name)
        if key:
            candidate_skills[key] = skill
    now = datetime.now(timezone.utc)
    jobs = database["job_posts"].find({
        "status": "open",
        "$or": [
            {"application_deadline": None},
            {
                "application_deadline": {
                    "$gte": now
                }
            }
        ]
    })

    recommendations = []
    for job in jobs:
        result = calculate_job_match(
            job=job,
            candidate_skills=candidate_skills
        )
        if result is None:
            continue
        if result["recommendation_score"] < minimum_score:
            continue
        recommendations.append(result)
    recommendations.sort(
        key=lambda item: (
            -item["recommendation_score"],
            -item["assessment_coverage"],
            item["job_id"]
        )
    )

    return {
        "total_recommendations": len(recommendations),
        "total_candidate_skills": len(candidate_skills),
        "recommendations": recommendations[:limit]
    }