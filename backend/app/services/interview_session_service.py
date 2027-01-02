from datetime import datetime, timezone

from bson import ObjectId

from app.config.database import get_database

from app.services.interview_question_service import (
    generate_questions
)

from app.services.ai_question_service import (
    generate_dynamic_questions
)

from app.services.interview_personalization_service import (
    build_interview_context
)


def get_session_collection():
    return get_database()["interview_sessions"]


def get_parsed_resume_skills(resume_id, user_id):

    if not resume_id or not ObjectId.is_valid(resume_id):
        return []

    database = get_database()

    parsed_resume = database["parsed_resumes"].find_one({
        "resume_id": str(resume_id),
        "user_id": str(user_id)
    })

    if not parsed_resume:
        return []

    information = parsed_resume.get("information") or {}

    skills = information.get("skills") or []

    return [
        skill.strip()
        for skill in skills
        if isinstance(skill, str) and skill.strip()
    ]


def create_interview_session(user, request_data):

    user_id = str(user["_id"])

    # 1. Get skills supplied in the interview request.
    skills = list(request_data.skills or [])

    skills = [
        skill.strip()
        for skill in skills
        if isinstance(skill, str) and skill.strip()
    ]

    # 2. Retrieve skills from the selected parsed resume.
    if request_data.resume_id:

        resume_skills = get_parsed_resume_skills(
            request_data.resume_id,
            user_id
        )

        skills = list(dict.fromkeys(skills + resume_skills))

    # 3. Use historical evidence only when the candidate opts in.
    personalization = None
    if request_data.personalize:
        personalization = build_interview_context(
            user_id=user_id,
            job_title=request_data.job_title,
            skills=skills,
            interview_type=request_data.interview_type,
            difficulty=request_data.difficulty
        )
        # All subsequent generation and stored metadata use the same difficulty.
        request_data = request_data.model_copy(
            update={"difficulty": personalization["difficulty"]}
        )

    # Generate questions using AI. The question bank remains the fallback.
    questions = generate_dynamic_questions(
        job_title=request_data.job_title,
        skills=skills,
        interview_type=request_data.interview_type,
        difficulty=request_data.difficulty,
        number_of_questions=request_data.number_of_questions,
        priority_skills=(
            personalization["priority_skills"] if personalization else None
        ),
        recent_questions=(
            personalization["recent_questions"] if personalization else None
        )
    )
    question_source = "ai" if questions else "question_bank"

    # 4. Fall back to the existing question bank.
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

    # 5. Prepare question fields.
    for question in questions:

        question["question_id"] = str(ObjectId())

        question.setdefault(
            "skill",
            skills[0] if skills else request_data.job_title
        )

        question.setdefault(
            "category",
            request_data.interview_type
        )

        question.setdefault(
            "difficulty",
            request_data.difficulty
        )

        question.setdefault("expected_topics", [])
        question.setdefault("is_adaptive", False)

    # 6. Create exactly one interview session.
    current_time = datetime.now(timezone.utc)

    session = {
        "user_id": user_id,
        "resume_id": request_data.resume_id,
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

    session["question_source"] = question_source

    if personalization:
        # Do not duplicate historical question text in the new session.
        session["personalization"] = {
            key: value
            for key, value in personalization.items()
            if key != "recent_questions"
        }

    result = get_session_collection().insert_one(session)

    session["_id"] = str(result.inserted_id)

    return session


def get_user_sessions(user_id):

    sessions = get_session_collection().find({
        "user_id": str(user_id)
    }).sort("created_at", -1)

    result = []

    for session in sessions:

        session["_id"] = str(session["_id"])

        result.append(session)

    return result


def get_user_session(session_id, user_id):

    if not ObjectId.is_valid(session_id):
        return None

    session = get_session_collection().find_one({
        "_id": ObjectId(session_id),
        "user_id": str(user_id)
    })

    if session:
        session["_id"] = str(session["_id"])

    return session
