
from bson import ObjectId

from app.config.database import get_database


def get_submission_collection():
    db = get_database()
    return db["coding_submissions"]


def serialize_submission(submission):
    return {
        "id": str(submission["_id"]),
        "question_id": str(submission["question_id"]),
        "language": submission["language"],
        "status": submission["status"],
        "score": submission.get("score", 0),
        "test_cases_passed": submission.get(
            "test_cases_passed", 0
        ),
        "total_test_cases": submission.get(
            "total_test_cases", 0
        ),
        "execution_time_ms": submission.get(
            "execution_time_ms"
        ),
        "memory_kb": submission.get("memory_kb"),
        "submitted_at": submission.get("submitted_at")
    }


def get_my_submissions(user_id):
    collection = get_submission_collection()

    submissions = collection.find(
        {"user_id": user_id}
    ).sort("submitted_at", -1)

    return [
        serialize_submission(submission)
        for submission in submissions
    ]


def get_submission_by_id(submission_id, user_id):

    if not ObjectId.is_valid(submission_id):
        return None

    collection = get_submission_collection()

    submission = collection.find_one({
        "_id": ObjectId(submission_id),
        "user_id": user_id
    })

    if not submission:
        return None

    return serialize_submission(submission)
