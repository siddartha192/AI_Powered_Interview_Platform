
from datetime import datetime, timezone
from math import isfinite

from app.config.database import get_database

from app.services.dashboard_service import (
    get_candidate_dashboard
)


def valid_score(value):

    if isinstance(value, bool):
        return None

    if not isinstance(value, (int, float)):
        return None

    if not isfinite(value):
        return None

    if not 0 <= value <= 100:
        return None

    return float(value)


def average_score(scores):

    if not scores:
        return None

    return round(sum(scores) / len(scores), 2)


def get_interview_performance(database, user_id):

    sessions = database["interview_sessions"]

    total_attempts = sessions.count_documents({
        "user_id": user_id
    })

    completed_sessions = sessions.find(
        {
            "user_id": user_id,
            "status": "completed"
        },
        {"_id": 1}
    )

    session_ids = [
        str(session["_id"])
        for session in completed_sessions
    ]

    scores_by_session = {}

    if session_ids:

        answers = database["interview_answers"].find(
            {
                "user_id": user_id,
                "session_id": {"$in": session_ids}
            },
            {
                "session_id": 1,
                "evaluation.score": 1
            }
        )

        for answer in answers:

            evaluation = answer.get("evaluation") or {}

            score = valid_score(
                evaluation.get("score")
            )

            if score is None:
                continue

            session_id = answer.get("session_id")

            scores_by_session.setdefault(
                session_id,
                []
            ).append(score)

    session_scores = [
        average_score(scores)
        for scores in scores_by_session.values()
        if scores
    ]

    return {
        "total_attempts": total_attempts,
        "assessed_attempts": len(session_scores),
        "average_score": average_score(session_scores)
    }


def get_coding_performance(database, user_id):

    submissions = database["coding_submissions"].find(
        {"user_id": user_id},
        {"score": 1}
    )

    total_attempts = 0
    scores = []

    for submission in submissions:

        total_attempts += 1

        score = valid_score(
            submission.get("score")
        )

        if score is not None:
            scores.append(score)

    return {
        "total_attempts": total_attempts,
        "assessed_attempts": len(scores),
        "average_score": average_score(scores)
    }


def generate_recommendations(
    interview,
    coding,
    skills,
    total_resumes,
    roadmap_completed
):

    recommendations = []

    interview_score = interview["average_score"]
    coding_score = coding["average_score"]

    if interview_score is None:
        recommendations.append(
            "Complete an AI mock interview to establish "
            "your interview performance baseline."
        )

    elif interview_score < 65:
        recommendations.append(
            "Review your interview feedback and practice "
            "role-specific technical and HR questions."
        )

    if coding_score is None:
        recommendations.append(
            "Submit coding practice solutions to establish "
            "your programming assessment baseline."
        )

    elif coding_score < 65:
        recommendations.append(
            "Practice programming fundamentals, data structures "
            "and problem-solving techniques."
        )

    weak_skills = [
        skill["skill_name"]
        for skill in skills
        if skill["score"] is not None
        and skill["score"] < 65
    ]

    if weak_skills:
        recommendations.append(
            "Prioritize improvement in: "
            + ", ".join(weak_skills[:5])
            + "."
        )

    unverified_skills = [
        skill["skill_name"]
        for skill in skills
        if skill["score"] is None
    ]

    if unverified_skills:
        recommendations.append(
            "Demonstrate your listed skills through interviews "
            "or coding assessments: "
            + ", ".join(unverified_skills[:5])
            + "."
        )

    if total_resumes == 0:
        recommendations.append(
            "Upload your resume and perform ATS analysis."
        )

    if roadmap_completed == 0:
        recommendations.append(
            "Explore a company-specific preparation roadmap "
            "and complete its learning topics."
        )

    if not recommendations:
        recommendations.append(
            "Continue practicing advanced interview questions "
            "and coding challenges while tracking your progress."
        )

    return recommendations


def get_candidate_performance_report(user_id: str):

    database = get_database()

    dashboard = get_candidate_dashboard(user_id)

    interview = get_interview_performance(
        database,
        user_id
    )

    coding = get_coding_performance(
        database,
        user_id
    )

    profile = database["candidate_skill_profiles"].find_one({
        "user_id": user_id
    }) or {}

    skills = []

    for skill in profile.get("skills", []):

        skill_name = skill.get("skill_name")

        if not isinstance(skill_name, str):
            continue

        if not skill_name.strip():
            continue

        skills.append({
            "skill_name": skill_name,
            "score": valid_score(skill.get("score")),
            "level": skill.get("level", "unverified")
        })

    assessed_skill_scores = [
        skill["score"]
        for skill in skills
        if skill["score"] is not None
    ]

    strengths = [
        skill["skill_name"]
        for skill in skills
        if skill["score"] is not None
        and skill["score"] >= 80
    ]

    improvement_areas = [
        skill["skill_name"]
        for skill in skills
        if skill["score"] is not None
        and skill["score"] < 65
    ]

    module_scores = [
        score
        for score in [
            interview["average_score"],
            coding["average_score"]
        ]
        if score is not None
    ]

    roadmap_completed = database[
        "candidate_roadmap_progress"
    ].count_documents({
        "user_id": user_id,
        "status": "completed"
    })

    roadmap_in_progress = database[
        "candidate_roadmap_progress"
    ].count_documents({
        "user_id": user_id,
        "status": "in_progress"
    })

    total_resume_analyses = database[
        "resume_analyses"
    ].count_documents({
        "user_id": user_id
    })

    recommendations = generate_recommendations(
        interview,
        coding,
        skills,
        dashboard["total_resumes"],
        roadmap_completed
    )

    if not skills:
        recommendations.append(
            "Build or refresh your skill profile from "
            "the Skill Analysis module."
        )

    return {
        "generated_at": datetime.now(timezone.utc),

        "assessment_score": average_score(module_scores),

        "assessed_modules": len(module_scores),

        "assessment_coverage": (
            len(module_scores) / 2
        ) * 100,

        "interview": interview,

        "coding": coding,

        "total_resumes": dashboard["total_resumes"],

        "total_resume_analyses": total_resume_analyses,

        "total_skills": len(skills),

        "assessed_skills": len(assessed_skill_scores),

        "overall_skill_score": average_score(
            assessed_skill_scores
        ),

        "skills": skills,

        "strengths": strengths,

        "improvement_areas": improvement_areas,

        "roadmap_completed_topics": roadmap_completed,

        "roadmap_in_progress_topics": roadmap_in_progress,

        "total_applications": dashboard["total_applications"],

        "application_status_counts": dashboard[
            "application_status_counts"
        ],

        "recommendations": recommendations
    }
