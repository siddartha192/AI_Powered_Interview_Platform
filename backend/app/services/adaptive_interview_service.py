from bson import ObjectId

from app.config import database as database_module

from app.services.llm_service import generate_ai_json
from app.services.interview_question_service import generate_questions

def generate_follow_up_question(
    job_title,
    weak_skill,
    previous_question,
    previous_answer,
    score,
    difficulty
):

    prompt = f"""
    You are an expert technical interviewer.

    Job role: {job_title}

    Weak skill: {weak_skill}

    Previous question:
    {previous_question}

    Candidate answer:
    {previous_answer}

    Candidate score:
    {score}/100

    Difficulty:
    {difficulty}

    Generate ONE new follow-up question.

    Requirements:
    1. Focus on the weak skill.
    2. Test understanding of the concept.
    3. Do not repeat the previous question.
    4. Use professional interview language.
    5. Include 3 to 5 expected evaluation topics.

    Return valid JSON:

    {{
        "question": "Follow-up question",
        "skill": "Skill name",
        "expected_topics": [
            "topic one",
            "topic two",
            "topic three"
        ]
    }}
    """

    result = generate_ai_json(prompt)

    if not isinstance(result, dict):
        return None

    question = result.get("question")
    skill = result.get("skill")
    topics = result.get("expected_topics")

    if (
        not isinstance(question, str)
        or not question.strip()
        or not isinstance(skill, str)
        or not skill.strip()
        or not isinstance(topics, list)
    ):
        return None

    topics = [
        topic.strip()
        for topic in topics
        if isinstance(topic, str) and topic.strip()
    ]

    if topics and question.strip().lower() != previous_question.strip().lower():

        return {
            "question_id": str(ObjectId()),
            "question": question.strip(),
            "skill": skill.strip(),
            "category": "technical",
            "difficulty": difficulty,
            "expected_topics": topics,
                "is_adaptive": True
        }

    # Fallback to the existing question bank.
    fallback_questions = generate_questions(
        skills=[weak_skill],
        interview_type="technical",
        difficulty=difficulty,
        number_of_questions=1
    )

    if not fallback_questions:
        return None

    fallback = fallback_questions[0]

    if fallback["question"].strip().lower() == previous_question.strip().lower():
        return None

    fallback["is_adaptive"] = True

    return fallback


def add_adaptive_question(
    session_id,
    user_id,
    question
):

    database = database_module.database

    if not ObjectId.is_valid(session_id):
        return False

    session = database["interview_sessions"].find_one({
        "_id": ObjectId(session_id),
        "user_id": user_id
    })

    if not session:
        return False

    if session.get("status") == "completed":
        return False

    maximum = session.get("max_adaptive_questions", 3)

    added = session.get("adaptive_questions_added", 0)

    if added >= maximum:
        return False

    result = database["interview_sessions"].update_one(
        {
            "_id": ObjectId(session_id),
            "user_id": user_id,
            "status": "in_progress",
            "adaptive_questions_added": added
        },
        {
            "$push": {
                "questions": question
            },
            "$inc": {
                "adaptive_questions_added": 1
            }
        }
    )

    return result.modified_count == 1