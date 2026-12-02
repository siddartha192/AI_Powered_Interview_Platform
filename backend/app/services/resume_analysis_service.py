
import re

from datetime import datetime, timezone

from fastapi import HTTPException

from app.config.database import get_database

from app.services.parsed_resume_service import (
    get_parsed_resume
)


STOP_WORDS = {
    "the", "and", "for", "with", "from",
    "this", "that", "are", "was", "will",
    "you", "your", "our", "have", "has",
    "job", "role", "work", "working",
    "experience", "candidate", "ability",
    "skills", "knowledge", "good", "strong"
}


def extract_keywords(text: str):

    words = re.findall(
        r"[a-zA-Z][a-zA-Z0-9+#.]*",
        text.lower()
    )

    return {
        word for word in words
        if len(word) > 2 and word not in STOP_WORDS
    }


def calculate_skill_match(
    resume_text: str,
    required_skills: list
):

    matched_skills = []
    missing_skills = []

    normalized_text = resume_text.lower()

    for skill in required_skills:

        skill = skill.strip()

        if not skill:
            continue

        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(skill.lower())
            + r"(?![a-z0-9])"
        )

        if re.search(pattern, normalized_text):

            matched_skills.append(skill)

        else:

            missing_skills.append(skill)

    total_skills = len(matched_skills) + len(missing_skills)

    if total_skills == 0:
        percentage = 0.0
    else:
        percentage = round(
            len(matched_skills) / total_skills * 100,
            2
        )

    return matched_skills, missing_skills, percentage


def calculate_keyword_match(
    resume_text: str,
    job_description: str
):

    resume_keywords = extract_keywords(resume_text)

    job_keywords = extract_keywords(job_description)

    if not job_keywords:
        return 0.0

    matched_keywords = resume_keywords.intersection(
        job_keywords
    )

    percentage = (
        len(matched_keywords) / len(job_keywords)
    ) * 100

    return round(percentage, 2)


def analyze_resume(
    user_id: str,
    resume_id: str,
    analysis_data
):

    parsed_resume = get_parsed_resume(
        resume_id,
        user_id
    )

    resume_text = parsed_resume["extracted_text"]

    required_skills = analysis_data.required_skills

    matched, missing, skill_percentage = calculate_skill_match(
        resume_text,
        required_skills
    )

    keyword_percentage = calculate_keyword_match(
        resume_text,
        analysis_data.job_description
    )

    overall_score = round(
        (skill_percentage * 0.80) +
        (keyword_percentage * 0.20),
        2
    )

    recommendations = []

    for skill in missing:

        recommendations.append(
            f"Develop or demonstrate experience in {skill}"
        )

    if not recommendations:

        recommendations.append(
            "Your resume includes all the specified required skills."
        )

    result = {
        "user_id": user_id,
        "resume_id": resume_id,
        "job_title": analysis_data.job_title,
        "required_skills": required_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "skill_match_percentage": skill_percentage,
        "keyword_match_percentage": keyword_percentage,
        "overall_match_score": overall_score,
        "recommendations": recommendations,
        "created_at": datetime.now(timezone.utc)
    }

    db = get_database()

    collection = db["resume_analyses"]

    insert_result = collection.insert_one(result)

    result["_id"] = str(insert_result.inserted_id)

    return result
