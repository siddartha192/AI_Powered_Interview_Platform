from datetime import datetime, timezone
from math import isfinite

from bson import ObjectId

from app.config.database import get_database
from app.services.job_analysis_service import normalize_skill


SKILL_CATEGORY_MAP = {
    "python": "Programming Languages",
    "java": "Programming Languages",
    "c": "Programming Languages",
    "c++": "Programming Languages",
    "javascript": "Programming Languages",
    "typescript": "Programming Languages",
    "react": "Frontend & UI",
    "html": "Frontend & UI",
    "css": "Frontend & UI",
    "node.js": "Backend & Frameworks",
    "fastapi": "Backend & Frameworks",
    "spring boot": "Backend & Frameworks",
    "django": "Backend & Frameworks",
    "express": "Backend & Frameworks",
    "rest api": "Backend & Frameworks",
    "sql": "Databases",
    "mysql": "Databases",
    "postgresql": "Databases",
    "mongodb": "Databases",
    "data structures": "CS Fundamentals",
    "algorithms": "CS Fundamentals",
    "oop": "CS Fundamentals",
    "system design": "CS Fundamentals",
    "machine learning": "AI & Data",
    "deep learning": "AI & Data",
    "git": "Tools & DevOps",
    "docker": "Tools & DevOps",
}


def get_skill_profile_collection():
    return get_database()["candidate_skill_profiles"]


def _categorize_skill(skill_name: str) -> str:
    normalized = normalize_skill(skill_name)
    return SKILL_CATEGORY_MAP.get(normalized, "Technical & Domain")


def _valid_assessment_score(score):
    """Accept only finite numeric scores on the platform's 0–100 scale."""
    return (
        isinstance(score, (int, float))
        and not isinstance(score, bool)
        and 0 <= score <= 100
        and isfinite(score)
    )


def _extract_candidate_evidence(database, user_id: str) -> dict:
    """Gather skill evidence from resumes, profile, interviews, coding, ATS, and roadmaps."""
    resume_skills_by_key = {}
    for resume in database["parsed_resumes"].find({"user_id": user_id}):
        skills = (resume.get("information") or {}).get("skills", [])
        for skill in skills:
            if isinstance(skill, str) and skill.strip():
                key = normalize_skill(skill)
                resume_skills_by_key.setdefault(key, skill.strip())

    profile_doc = database["candidate_profiles"].find_one({"user_id": user_id}) or {}
    profile_skills_by_key = {}
    for skill in profile_doc.get("skills", []):
        if isinstance(skill, str) and skill.strip():
            key = normalize_skill(skill)
            profile_skills_by_key.setdefault(key, skill.strip())

    interview_scores = {}
    interview_display_names = {}
    for answer in database["interview_answers"].find({"user_id": user_id}):
        skill = answer.get("skill")
        if not skill:
            session_id = answer.get("session_id")
            if session_id and ObjectId.is_valid(session_id):
                session = database["interview_sessions"].find_one({
                    "_id": ObjectId(session_id),
                    "user_id": user_id,
                })
                if session:
                    for question in session.get("questions", []):
                        if question.get("question_id") == answer.get("question_id"):
                            skill = question.get("skill")
                            break

        if not skill or not isinstance(skill, str):
            continue

        score = (answer.get("evaluation") or {}).get("score")
        if not _valid_assessment_score(score):
            continue

        key = normalize_skill(skill)
        interview_display_names.setdefault(key, skill.strip())
        interview_scores.setdefault(key, []).append(float(score))

    coding_scores = {}
    coding_display_names = {}
    coding_submission_scores = []
    coding_submissions = list(database["coding_submissions"].find({"user_id": user_id}))
    question_ids = [
        ObjectId(sub["question_id"])
        for sub in coding_submissions
        if isinstance(sub.get("question_id"), str) and ObjectId.is_valid(sub["question_id"])
    ]
    questions_by_id = {}
    if question_ids:
        for question in database["coding_questions"].find({"_id": {"$in": question_ids}}):
            questions_by_id[str(question["_id"])] = question

    for sub in coding_submissions:
        sub_score = sub.get("score")
        if not _valid_assessment_score(sub_score):
            continue
        coding_submission_scores.append(float(sub_score))

        question = questions_by_id.get(str(sub.get("question_id")))
        topics = (question or {}).get("topics", [])
        if not topics:
            topics = ["Problem Solving"]
        for topic in topics:
            if isinstance(topic, str) and topic.strip():
                key = normalize_skill(topic)
                coding_display_names.setdefault(key, topic.strip())
                coding_scores.setdefault(key, []).append(float(sub_score))

    ats_missing_by_key = {}
    for analysis in database["resume_analyses"].find({"user_id": user_id}).sort("created_at", -1).limit(5):
        for skill in analysis.get("missing_skills", []):
            if isinstance(skill, str) and skill.strip():
                key = normalize_skill(skill)
                ats_missing_by_key.setdefault(key, skill.strip())

    roadmap_completed = database["candidate_roadmap_progress"].count_documents({
        "user_id": user_id,
        "status": "completed",
    })
    roadmap_in_progress = database["candidate_roadmap_progress"].count_documents({
        "user_id": user_id,
        "status": "in_progress",
    })

    return {
        "resume_skills_by_key": resume_skills_by_key,
        "profile_skills_by_key": profile_skills_by_key,
        "interview_scores": interview_scores,
        "interview_display_names": interview_display_names,
        "coding_scores": coding_scores,
        "coding_display_names": coding_display_names,
        "coding_submission_scores": coding_submission_scores,
        "ats_missing_by_key": ats_missing_by_key,
        "roadmap_completed": roadmap_completed,
        "roadmap_in_progress": roadmap_in_progress,
    }


def build_candidate_skill_profile(user_id: str) -> dict:
    database = get_database()
    evidence = _extract_candidate_evidence(database, user_id)

    all_keys = set(evidence["resume_skills_by_key"])
    all_keys.update(evidence["profile_skills_by_key"])
    all_keys.update(evidence["interview_scores"])
    all_keys.update(evidence["coding_scores"])

    skill_details = []
    strengths = []
    improvement_areas = []
    all_assessed_scores = []
    categories = {}

    for key in sorted(all_keys):
        display_name = (
            evidence["resume_skills_by_key"].get(key)
            or evidence["profile_skills_by_key"].get(key)
            or evidence["interview_display_names"].get(key)
            or evidence["coding_display_names"].get(key)
            or key.title()
        )

        i_scores = evidence["interview_scores"].get(key, [])
        c_scores = evidence["coding_scores"].get(key, [])
        combined_scores = i_scores + c_scores

        avg_score = (
            round(sum(combined_scores) / len(combined_scores), 2)
            if combined_scores else None
        )
        interview_avg = round(sum(i_scores) / len(i_scores), 2) if i_scores else None
        coding_avg = round(sum(c_scores) / len(c_scores), 2) if c_scores else None

        has_resume = key in evidence["resume_skills_by_key"]
        has_profile = key in evidence["profile_skills_by_key"]

        if avg_score is None:
            level = "resume_listed" if has_resume else "self_reported"
        elif avg_score >= 80:
            level = "strong"
            strengths.append(display_name)
        elif avg_score >= 65:
            level = "developing"
        else:
            level = "needs_improvement"
            improvement_areas.append(display_name)

        if avg_score is not None:
            all_assessed_scores.append(avg_score)

        category = _categorize_skill(display_name)
        categories.setdefault(category, []).append(display_name)

        skill_details.append({
            "skill_name": display_name,
            "score": avg_score,
            "level": level,
            "category": category,
            "interview_count": len(i_scores),
            "coding_count": len(c_scores),
            "interview_average_score": interview_avg,
            "coding_average_score": coding_avg,
            "resume_evidence": has_resume,
            "profile_evidence": has_profile,
        })

    overall_score = (
        round(sum(all_assessed_scores) / len(all_assessed_scores), 2)
        if all_assessed_scores else None
    )

    coding_scores_list = evidence["coding_submission_scores"]
    coding_average_score = (
        round(sum(coding_scores_list) / len(coding_scores_list), 2)
        if coding_scores_list else None
    )

    missing_from_ats = [
        name for key, name in evidence["ats_missing_by_key"].items()
        if key not in all_keys
    ]

    profile = {
        "user_id": user_id,
        "skills": skill_details,
        "overall_score": overall_score,
        "strengths": strengths,
        "improvement_areas": improvement_areas,
        "missing_skills_from_analyses": sorted(missing_from_ats),
        "skill_categories": categories,
        "total_coding_submissions": len(coding_scores_list),
        "coding_average_score": coding_average_score,
        "roadmap_completed_topics": evidence["roadmap_completed"],
        "roadmap_in_progress_topics": evidence["roadmap_in_progress"],
        "updated_at": datetime.now(timezone.utc),
    }

    get_skill_profile_collection().update_one(
        {"user_id": user_id},
        {"$set": profile},
        upsert=True,
    )

    return profile


def get_candidate_skill_profile(user_id: str):
    profile = get_skill_profile_collection().find_one({"user_id": user_id})
    if profile:
        profile["_id"] = str(profile["_id"])
    return profile


def analyze_skill_gap_for_target(
    user_id: str,
    target_role: str,
    required_skills: list[str],
) -> dict:

    profile = build_candidate_skill_profile(user_id)

    candidate_by_key = {
        normalize_skill(item["skill_name"]): item
        for item in profile.get("skills", [])
    }

    matched_skills = []
    developing_skills = []
    unverified_skills = []
    weak_skills = []
    missing_skills = []

    skill_breakdown = []
    seen_keys = set()

    total_score = 0.0
    assessed_count = 0

    for raw_skill in required_skills:

        skill_label = (raw_skill or "").strip()

        if not skill_label:
            continue

        key = normalize_skill(skill_label)

        if not key or key in seen_keys:
            continue

        seen_keys.add(key)

        candidate_entry = candidate_by_key.get(key)

        if not candidate_entry:

            missing_skills.append(skill_label)

            skill_breakdown.append({
                "skill": skill_label,
                "status": "missing",
                "score": None,
                "recommendation": (
                    f"Learn {skill_label} fundamentals "
                    "and complete a practical assessment."
                ),
            })

            continue

        score = candidate_entry.get("score")

        if score is None:

            unverified_skills.append(skill_label)

            status_label = "unverified"

            recommendation = (
                f"{skill_label} is present in your profile "
                "but has not been assessed. Complete a "
                "mock interview or relevant coding task."
            )

        else:

            score = max(
                0.0,
                min(100.0, float(score))
            )

            total_score += score

            assessed_count += 1

            if score >= 80:

                matched_skills.append(skill_label)

                status_label = "strong"

                recommendation = (
                    f"Strong assessed performance in "
                    f"{skill_label}. Continue practicing "
                    "advanced concepts."
                )

            elif score >= 65:

                developing_skills.append(skill_label)

                status_label = "developing"

                recommendation = (
                    f"Developing proficiency in "
                    f"{skill_label} ({score}%). "
                    "Practice deeper concepts."
                )

            else:

                weak_skills.append(skill_label)

                status_label = "needs_improvement"

                recommendation = (
                    f"Prioritize {skill_label}. "
                    f"Current assessment score is {score}%."
                )

        skill_breakdown.append({
            "skill": skill_label,
            "status": status_label,
            "score": score,
            "recommendation": recommendation,
        })

    total_required = len(seen_keys)

    readiness_score = 0.0
    skill_coverage = 0.0
    assessment_coverage = 0.0

    if total_required > 0:

        readiness_score = round(
            total_score / total_required,
            2
        )

        skill_coverage = round(
            (
                total_required - len(missing_skills)
            ) / total_required * 100,
            2
        )

        assessment_coverage = round(
            assessed_count / total_required * 100,
            2
        )

    recommendations = []

    if missing_skills:

        recommendations.append(
            f"Priority missing skills for {target_role}: "
            f"{', '.join(missing_skills)}."
        )

    if weak_skills:

        recommendations.append(
            "Strengthen weak evaluated skills: "
            f"{', '.join(weak_skills)}."
        )

    if unverified_skills:

        recommendations.append(
            "Validate your unassessed skills through "
            "mock interviews or coding practice: "
            f"{', '.join(unverified_skills)}."
        )

    if developing_skills:

        recommendations.append(
            "Improve developing skills through deeper "
            "practice and practical projects: "
            f"{', '.join(developing_skills)}."
        )

    if total_required > 0 and (
        len(matched_skills) == total_required
    ):

        recommendations.append(
            f"All required skills for {target_role} "
            "have strong assessment scores. Continue "
            "with company roadmaps and timed interviews."
        )

    return {
        "target_role": target_role,
        "readiness_score": readiness_score,
        "skill_coverage_percentage": skill_coverage,
        "assessment_coverage_percentage": assessment_coverage,
        "matched_skills": matched_skills,
        "developing_skills": developing_skills,
        "unverified_skills": unverified_skills,
        "weak_skills": weak_skills,
        "missing_skills": missing_skills,
        "skill_breakdown": skill_breakdown,
        "recommendations": recommendations,
        "profile_overall_score": profile.get("overall_score"),
    }
