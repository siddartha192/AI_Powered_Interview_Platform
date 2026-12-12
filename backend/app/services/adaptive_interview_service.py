
from bson import ObjectId

from app.config.database import get_database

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

    if isinstance(result, dict):

        question_text = result.get("question")
        skill = result.get("skill")
        topics = result.get("expected_topics")

        if (
            isinstance(question_text, str)
            and question_text.strip()
            and isinstance(skill, str)
            and skill.strip()
            and isinstance(topics, list)
        ):

            topics = [
                topic.strip()
                for topic in topics
                if isinstance(topic, str) and topic.strip()
            ]

            if (
                topics
                and question_text.strip().lower()
                != previous_question.strip().lower()
            ):

                return {
                    "question_id": str(ObjectId()),
                    "question": question_text.strip(),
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

    if (
        fallback.get("question", "").strip().lower()
        == previous_question.strip().lower()
    ):
        return None

    fallback["question_id"] = str(ObjectId())
    fallback.setdefault("skill", weak_skill)
    fallback.setdefault("category", "technical")
    fallback.setdefault("difficulty", difficulty)
    fallback.setdefault("expected_topics", [])
    fallback["is_adaptive"] = True

    return fallback


def add_adaptive_question(
    session_id,
    user_id,
    question
):

    if not ObjectId.is_valid(session_id):
        return False

    if not question or not question.get("question_id"):
        return False

    database = get_database()

    sessions = database["interview_sessions"]

    session = sessions.find_one({
        "_id": ObjectId(session_id),
        "user_id": str(user_id)
    })

    if not session:
        return False

    if session.get("status") != "in_progress":
        return False

    maximum = session.get("max_adaptive_questions", 3)

    try:
        maximum = max(0, int(maximum))
    except (TypeError, ValueError):
        maximum = 3

    if maximum == 0:
        return False

    # Atomic update prevents concurrent requests from
    # exceeding the maximum adaptive-question count.
    result = sessions.update_one(
        {
            "_id": ObjectId(session_id),
            "user_id": str(user_id),
            "status": "in_progress",
            "adaptive_questions_added": {
                "$lt": maximum
            },
            "questions.question_id": {
                "$ne": question["question_id"]
            }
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
