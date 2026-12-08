
from datetime import datetime, timezone

from bson import ObjectId

from app.config.database import get_database


def get_skill_profile_collection():

    return get_database()["candidate_skill_profiles"]


def build_candidate_skill_profile(user_id):

    database = get_database()

    # 1. Retrieve parsed resumes for this candidate.
    parsed_resumes = database["parsed_resumes"].find({
        "user_id": user_id
    })

    resume_skills = set()

    for resume in parsed_resumes:

        information = resume.get("information", {})

        skills = information.get("skills", [])

        for skill in skills:

            if isinstance(skill, str) and skill.strip():

                resume_skills.add(skill.strip())

    # 2. Retrieve interview answers.
    answers = database["interview_answers"].find({
        "user_id": user_id
    })

    skill_scores = {}

    for answer in answers:

        skill = answer.get("skill")

        # Older answers may not contain a skill field.
        if not skill:

            session_id = answer.get("session_id")

            session = None

            if session_id and ObjectId.is_valid(session_id):

                session = database["interview_sessions"].find_one({
                    "_id": ObjectId(session_id),
                    "user_id": user_id
                })

            if session:

                for question in session.get("questions", []):

                    if (
                        question.get("question_id")
                        == answer.get("question_id")
                    ):

                        skill = question.get("skill")

                        break

        if not skill:
            continue

        evaluation = answer.get("evaluation", {})

        score = evaluation.get("score")

        if not isinstance(score, (int, float)):
            continue

        skill_scores.setdefault(
            skill,
            []
        ).append(score)

    # 3. Combine resume and interview evidence.
    all_skills = resume_skills.union(
        skill_scores.keys()
    )

    skill_details = []

    strengths = []

    improvement_areas = []

    all_interview_scores = []

    for skill in sorted(all_skills):

        scores = skill_scores.get(skill, [])

        average_score = (
            round(sum(scores) / len(scores), 2)
            if scores else None
        )

        if average_score is None:

            level = "resume_listed"

        elif average_score >= 80:

            level = "strong"

            strengths.append(skill)

        elif average_score >= 65:

            level = "developing"

        else:

            level = "needs_improvement"

            improvement_areas.append(skill)

        if average_score is not None:

            all_interview_scores.append(average_score)

        skill_details.append({
            "skill_name": skill,
            "score": average_score,
            "level": level,
            "interview_count": len(scores),
            "resume_evidence": skill in resume_skills
        })

    # 4. Calculate overall interview score.
    overall_score = (

        round(
            sum(all_interview_scores)
            / len(all_interview_scores),
            2
        )

        if all_interview_scores else None
    )

    profile = {
        "user_id": user_id,
        "skills": skill_details,
        "overall_score": overall_score,
        "strengths": strengths,
        "improvement_areas": improvement_areas,
        "updated_at": datetime.now(timezone.utc)
    }

    # 5. Save or update the skill profile.
    get_skill_profile_collection().update_one(
        {"user_id": user_id},
        {"$set": profile},
        upsert=True
    )

    return profile


def get_candidate_skill_profile(user_id):

    profile = get_skill_profile_collection().find_one({
        "user_id": user_id
    })

    if profile:

        profile["_id"] = str(profile["_id"])

    return profile
