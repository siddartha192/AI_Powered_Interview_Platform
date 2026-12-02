
from datetime import datetime, timezone

from app.config.database import get_database

from app.services.parsed_resume_service import (
    get_parsed_resume
)


SKILL_ALIASES = {
    "js": "javascript",
    "reactjs": "react",
    "nodejs": "node.js",
    "mongodb": "mongodb",
    "mongo": "mongodb",
    "postgres": "postgresql",
    "spring": "spring boot",
    "restful api": "rest api"
}


def normalize_skill(skill: str):

    skill = skill.strip().lower()

    return SKILL_ALIASES.get(
        skill,
        skill
    )


def analyze_job_role(
    job_data
):

    normalized_skills = []

    for skill in job_data.required_skills:

        normalized = normalize_skill(skill)

        if normalized and normalized not in normalized_skills:
            normalized_skills.append(normalized)

    return {
        "job_title": job_data.job_title,
        "job_description": job_data.job_description,
        "required_skills": normalized_skills,
        "created_at": datetime.now(timezone.utc)
    }


def calculate_skill_gap(
    candidate_skills: list,
    required_skills: list
):

    candidate_set = {
        normalize_skill(skill)
        for skill in candidate_skills
    }

    required_set = {
        normalize_skill(skill)
        for skill in required_skills
    }

    matched = sorted(
        candidate_set.intersection(required_set)
    )

    missing = sorted(
        required_set.difference(candidate_set)
    )

    if not required_set:
        match_percentage = 0.0
    else:
        match_percentage = round(
            len(matched) / len(required_set) * 100,
            2
        )

    gap_percentage = round(
        100 - match_percentage,
        2
    )

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "match_percentage": match_percentage,
        "gap_percentage": gap_percentage
    }


def generate_skill_recommendations(
    missing_skills: list
):

    recommendations = []

    for skill in missing_skills:

        recommendations.append(
            f"Study {skill} and build a practical project demonstrating it."
        )

    if not recommendations:

        recommendations.append(
            "All listed required skills were detected in the resume. "
            "Continue strengthening practical experience."
        )

    return recommendations


def analyze_candidate_job_fit(
    user_id: str,
    resume_id: str,
    job_data
):

    parsed_resume = get_parsed_resume(
        resume_id,
        user_id
    )

    candidate_skills = parsed_resume.get(
        "information",
        {}
    ).get("skills", [])

    job_analysis = analyze_job_role(
        job_data
    )

    skill_result = calculate_skill_gap(
        candidate_skills,
        job_analysis["required_skills"]
    )

    recommendations = generate_skill_recommendations(
        skill_result["missing_skills"]
    )

    result = {
        "user_id": user_id,
        "resume_id": resume_id,
        "job_title": job_analysis["job_title"],
        "job_description": job_analysis["job_description"],
        "required_skills": job_analysis["required_skills"],
        "matched_skills": skill_result["matched_skills"],
        "missing_skills": skill_result["missing_skills"],
        "match_percentage": skill_result["match_percentage"],
        "gap_percentage": skill_result["gap_percentage"],
        "recommendations": recommendations,
        "created_at": datetime.now(timezone.utc)
    }

    db = get_database()

    collection = db["job_skill_analyses"]

    insert_result = collection.insert_one(result)

    result["_id"] = str(insert_result.inserted_id)

    return result
