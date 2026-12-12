
from datetime import datetime, timezone

from bson import ObjectId

from app.config.database import get_database

from app.services.ai_answer_evaluation_service import (
    evaluate_answer_with_ai
)

from app.services.adaptive_interview_service import (
    generate_follow_up_question,
    add_adaptive_question
)


def get_answer_collection():
    return get_database()["interview_answers"]


def submit_interview_answer(
    session_id,
    user_id,
    question_id,
    answer_text
):

    if not ObjectId.is_valid(session_id):
        return None, "Invalid session ID"

    database = get_database()

    session = database["interview_sessions"].find_one({
        "_id": ObjectId(session_id),
        "user_id": str(user_id)
    })

    if not session:
        return None, "Interview session not found"

    if session.get("status") == "completed":
        return None, "Interview session is already completed"

    # 1. Find the requested question.
    question = None

    for item in session.get("questions", []):

        if item.get("question_id") == question_id:
            question = item
            break

    if not question:
        return None, "Question not found in this session"

    # 2. Prevent duplicate answers.
    existing_answer = get_answer_collection().find_one({
        "session_id": session_id,
        "question_id": question_id,
        "user_id": str(user_id)
    })

    if existing_answer:
        return None, "An answer has already been submitted for this question"

    # 3. Evaluate the candidate's answer.
    evaluation = evaluate_answer_with_ai(
        question=question["question"],
        answer_text=answer_text,
        expected_topics=question.get("expected_topics", []),
        difficulty=question.get("difficulty", "medium")
    )

    if not isinstance(evaluation, dict):
        return None, "Unable to evaluate the submitted answer"

    # 4. Save the evaluated answer.
    answer_document = {
        "user_id": str(user_id),
        "session_id": session_id,
        "skill": question.get("skill", "General"),
        "question_id": question_id,
        "question_text": question["question"],
        "answer_text": answer_text,
        "evaluation": evaluation,
        "submitted_at": datetime.now(timezone.utc),
        "adaptive_question_added": False
    }

    result = get_answer_collection().insert_one(
        answer_document
    )

    answer_document["_id"] = str(result.inserted_id)

    # 5. Generate a follow-up question for a weak answer.
    score = evaluation.get("score", 0)

    try:
        score = float(score)
    except (TypeError, ValueError):
        score = 0

    if score < 65:
        try:
            follow_up = generate_follow_up_question(
                job_title=session["job_title"],
                weak_skill=question.get("skill", "General"),
                previous_question=question["question"],
                previous_answer=answer_text,
                score=score,
                difficulty=session["difficulty"]
            )
        except Exception:
            follow_up = None

        if follow_up:

            adaptive_question_added = add_adaptive_question(
                session_id=session_id,
                user_id=str(user_id),
                question=follow_up
            )

            answer_document["adaptive_question_added"] = (
                adaptive_question_added
            )

            if adaptive_question_added:
                get_answer_collection().update_one(
                    {"_id": result.inserted_id},
                    {
                        "$set": {
                            "adaptive_question_added": True
                        }
                    }
                )

    return answer_document, None


def get_session_answers(session_id, user_id):

    answers = get_answer_collection().find({
        "session_id": session_id,
        "user_id": str(user_id)
    }).sort("submitted_at", 1)

    result = []

    for answer in answers:

        answer["_id"] = str(answer["_id"])

        result.append(answer)

    return result


def complete_interview_session(session_id, user_id):

    if not ObjectId.is_valid(session_id):
        return None, "Invalid session ID"

    database = get_database()

    sessions = database["interview_sessions"]

    session = sessions.find_one({
        "_id": ObjectId(session_id),
        "user_id": str(user_id)
    })

    if not session:
        return None, "Interview session not found"

    if session.get("status") == "completed":
        return None, "Interview session is already completed"

    answers = get_session_answers(session_id, user_id)

    total_questions = len(session.get("questions", []))

    if len(answers) < total_questions:
        return None, (
            "Please answer all questions before completing the interview"
        )

    result = sessions.update_one(
        {
            "_id": ObjectId(session_id),
            "user_id": str(user_id),
            "status": "in_progress"
        },
        {
            "$set": {
                "status": "completed",
                "completed_at": datetime.now(timezone.utc)
            }
        }
    )

    if result.modified_count != 1:
        return None, "Unable to complete interview session"

    return {
        "message": "Interview completed successfully",
        "session_id": session_id
    }, None


def generate_interview_report(session_id, user_id):

    if not ObjectId.is_valid(session_id):
        return None

    database = get_database()

    session = database["interview_sessions"].find_one({
        "_id": ObjectId(session_id),
        "user_id": str(user_id)
    })

    if not session:
        return None

    answers = get_session_answers(session_id, user_id)

    scores = []

    for answer in answers:

        score = answer.get("evaluation", {}).get("score", 0)

        try:
            scores.append(float(score))
        except (TypeError, ValueError):
            continue

    average_score = (
        sum(scores) / len(scores)
        if scores else 0
    )

    return {
        "session_id": session_id,
        "job_title": session.get("job_title"),
        "interview_type": session.get("interview_type"),
        "difficulty": session.get("difficulty"),
        "status": session.get("status"),
        "total_questions": len(session.get("questions", [])),
        "answered_questions": len(answers),
        "average_score": round(average_score, 2),
        "answers": answers,
        "created_at": session.get("created_at"),
        "completed_at": session.get("completed_at")
    }


def get_next_unanswered_question(session_id, user_id):

    if not ObjectId.is_valid(session_id):
        return None

    session = get_database()["interview_sessions"].find_one({
        "_id": ObjectId(session_id),
        "user_id": str(user_id)
    })

    if not session:
        return None

    if session.get("status") == "completed":
        return None

    answers = get_session_answers(session_id, user_id)

    answered_ids = {
        answer["question_id"]
        for answer in answers
    }

    # Adaptive questions are prioritized.
    ordered_questions = sorted(
        session.get("questions", []),
        key=lambda question: not question.get("is_adaptive", False)
    )

    for question in ordered_questions:

        if question.get("question_id") not in answered_ids:

            return {
                "question_id": question["question_id"],
                "question": question["question"],
                "skill": question.get("skill", "General"),
                "category": question.get("category", "technical"),
                "difficulty": question.get("difficulty", "medium"),
                "is_adaptive": question.get("is_adaptive", False)
            }

    return None
