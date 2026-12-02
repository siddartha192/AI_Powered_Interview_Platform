from datetime import datetime, timezone
from bson import ObjectId

import app.config.database as database_config

from app.services.ai_answer_evaluation_service import (
    evaluate_answer_with_ai
)

from app.services.adaptive_interview_service import (
    generate_follow_up_question,
    add_adaptive_question
)

def get_answer_collection():

    return database_config.database["interview_answers"]


def submit_interview_answer(
    session_id,
    user_id,
    question_id,
    answer_text
):

    if not ObjectId.is_valid(session_id):
        return None, "Invalid session ID"

    session = database_config.database["interview_sessions"].find_one({

        "_id": ObjectId(session_id),

        "user_id": user_id

    })

    if not session:
        return None, "Interview session not found"

    if session["status"] == "completed":
        return None, "Interview session is already completed"

    # Find the requested question in this session.
    question = None

    for item in session["questions"]:

        if item["question_id"] == question_id:

            question = item

            break

    if not question:
        return None, "Question not found in this session"

    # Prevent duplicate answers for the same question.
    existing_answer = get_answer_collection().find_one({

        "session_id": session_id,

        "question_id": question_id,

        "user_id": user_id

    })

    if existing_answer:
        return None, "An answer has already been submitted for this question"

    evaluation = evaluate_answer_with_ai(

        question=question["question"],

        answer_text=answer_text,

        expected_topics=question.get(
            "expected_topics",
            []
        ),

        difficulty=question.get(
            "difficulty",
            "medium"
        )

    )

    answer_document = {

        "user_id": user_id,

        "session_id": session_id,

        "skill": question["skill"],

        "question_id": question_id,

        "question_text": question["question"],

        "answer_text": answer_text,

        "evaluation": evaluation,

        "submitted_at": datetime.now(timezone.utc)
    }

    result = get_answer_collection().insert_one(
        answer_document
    )

    answer_document["_id"] = str(result.inserted_id)

        # Check whether an adaptive question is needed.
    adaptive_question_added = False

    score = evaluation.get("score", 0)

    if score < 65:

        follow_up = generate_follow_up_question(

            job_title=session["job_title"],

            weak_skill=question["skill"],

            previous_question=question["question"],

            previous_answer=answer_text,

            score=score,

            difficulty=session["difficulty"]

        )

        if follow_up:

            adaptive_question_added = add_adaptive_question(

                session_id=session_id,

                user_id=user_id,

                question=follow_up

            )

        answer_document["adaptive_question_added"] = (
            adaptive_question_added
        )

    return answer_document, None

def get_session_answers(session_id, user_id):

    answers = get_answer_collection().find({

        "session_id": session_id,

        "user_id": user_id

    }).sort("submitted_at", 1)

    result = []

    for answer in answers:

        answer["_id"] = str(answer["_id"])

        result.append(answer)

    return result


def complete_interview_session(session_id, user_id):

    if not ObjectId.is_valid(session_id):
        return None, "Invalid session ID"

    session = database_config.database["interview_sessions"].find_one({

        "_id": ObjectId(session_id),

        "user_id": user_id

    })

    if not session:
        return None, "Interview session not found"

    if session["status"] == "completed":
        return None, "Interview session is already completed"

    answers = get_session_answers(session_id, user_id)

    total_questions = len(session["questions"])

    if len(answers) < total_questions:

        return None, (
            "Please answer all questions before completing the interview"
        )

    database_config.database["interview_sessions"].update_one(

        {"_id": ObjectId(session_id), "user_id": user_id},

        {
            "$set": {
                "status": "completed",
                "completed_at": datetime.now(timezone.utc)
            }
        }

    )

    return {
        "message": "Interview completed successfully",
        "session_id": session_id
    }, None


def generate_interview_report(session_id, user_id):

    if not ObjectId.is_valid(session_id):
        return None

    session = database_config.database["interview_sessions"].find_one({

        "_id": ObjectId(session_id),

        "user_id": user_id

    })

    if not session:
        return None

    answers = get_session_answers(session_id, user_id)

    scores = [
        answer["evaluation"]["score"]
        for answer in answers
    ]

    average_score = (
        sum(scores) / len(scores)
        if scores else 0
    )

    return {

        "session_id": session_id,

        "job_title": session["job_title"],

        "interview_type": session["interview_type"],

        "difficulty": session["difficulty"],

        "status": session["status"],

        "total_questions": len(session["questions"]),

        "answered_questions": len(answers),

        "average_score": round(average_score, 2),

        "answers": answers,

        "created_at": session["created_at"],

        "completed_at": session["completed_at"]
    }


def get_next_unanswered_question(session_id, user_id):

    from bson import ObjectId

    if not ObjectId.is_valid(session_id):
        return None

    session = database_config.database[
        "interview_sessions"
    ].find_one({
        "_id": ObjectId(session_id),
        "user_id": user_id
    })

    if not session:
        return None

    answers = get_session_answers(session_id, user_id)

    answered_ids = {
        answer["question_id"]
        for answer in answers
    }

    ordered_questions = sorted(
        session["questions"],
        key=lambda q: not q.get("is_adaptive", False)
    )

    for question in ordered_questions:

        if question["question_id"] not in answered_ids:

            return {
                "question_id": question["question_id"],
                "question": question["question"],
                "skill": question["skill"],
                "category": question["category"],
                "difficulty": question["difficulty"],
                "is_adaptive": question.get(
                    "is_adaptive",
                    False
                )
            }

    return None