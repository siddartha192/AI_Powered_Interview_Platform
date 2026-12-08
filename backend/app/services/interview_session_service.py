
from datetime import datetime, timezone

from bson import ObjectId

from app.config.database import get_database

from app.services.interview_question_service import (
    generate_questions
)

from app.services.ai_question_service import (
    generate_dynamic_questions
)


def get_session_collection():

    return get_database()["interview_sessions"]


def get_parsed_resume_skills(
    resume_id,
    user_id
):

    if not ObjectId.is_valid(resume_id):
        return []

    database = get_database()

    parsed_collection = database["parsed_resumes"]

    parsed_resume = parsed_collection.find_one({
        "resume_id": resume_id,
        "user_id": user_id
    })

    if not parsed_resume:
        return []

    information = parsed_resume.get("information", {})

    return information.get("skills", [])


def create_interview_session(
    user,
    request_data
):

    user_id = str(user["_id"])

    skills = list(request_data.skills)

    # 1. Retrieve skills from the selected parsed resume.
    if request_data.resume_id:

        resume_skills = get_parsed_resume_skills(
            request_data.resume_id,
            user_id
        )

        skills = list(set(skills + resume_skills))

    # 2. Generate questions using AI.
    questions = generate_dynamic_questions(
        job_title=request_data.job_title,
        skills=skills,
        interview_type=request_data.interview_type,
        difficulty=request_data.difficulty,
        number_of_questions=request_data.number_of_questions
    )

    # 3. Fall back to the question bank.
    if not questions:

        questions = generate_questions(
            skills=skills,
            interview_type=request_data.interview_type,
            difficulty=request_data.difficulty,
            number_of_questions=request_data.number_of_questions
        )

    if not questions:

        raise ValueError(
            "Unable to generate interview questions"
        )

    # 4. Add unique IDs to every question.
    for question in questions:

        question["question_id"] = str(ObjectId())

        question.setdefault(
            "category",
            request_data.interview_type
        )

        question.setdefault(
            "difficulty",
            request_data.difficulty
        )

    # 5. Create exactly one interview session.
    current_time = datetime.now(timezone.utc)

    session = {
        "user_id": user_id,
        "job_title": request_data.job_title,
        "interview_type": request_data.interview_type,
        "difficulty": request_data.difficulty,
        "status": "in_progress",
        "questions": questions,
        "created_at": current_time,
        "max_adaptive_questions": request_data.max_adaptive_questions,
        "adaptive_questions_added": 0,
        "completed_at": None
    }

    result = get_session_collection().insert_one(session)

    session["_id"] = str(result.inserted_id)

    return session


def get_user_sessions(user_id):

    sessions = get_session_collection().find({
        "user_id": user_id
    }).sort("created_at", -1)

    result = []

    for session in sessions:

        session["_id"] = str(session["_id"])

        result.append(session)

    return result


def get_user_session(
    session_id,
    user_id
):

    if not ObjectId.is_valid(session_id):
        return None

    session = get_session_collection().find_one({
        "_id": ObjectId(session_id),
        "user_id": user_id
    })

    if session:

        session["_id"] = str(session["_id"])

    return session
