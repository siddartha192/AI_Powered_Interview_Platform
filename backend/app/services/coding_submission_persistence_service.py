from datetime import datetime, timezone

import app.config.database as database_module


def get_submission_collection():
    return database_module.database["coding_submissions"]


def save_coding_submission(
    user_id,
    question_id,
    language,
    source_code,
    evaluation
):
    collection = get_submission_collection()

    submission = {
        "user_id": user_id,
        "question_id": question_id,
        "language": language,
        "source_code": source_code,

        "status": evaluation["status"],
        "score": evaluation["score"],

        "test_cases_passed": evaluation[
            "test_cases_passed"
        ],
        "total_test_cases": evaluation[
            "total_test_cases"
        ],

        "execution_time_ms": evaluation[
            "execution_time_ms"
        ],
        "memory_kb": evaluation["memory_kb"],

        "test_results": evaluation["test_results"],

        "submitted_at": datetime.now(timezone.utc)
    }

    result = collection.insert_one(submission)

    return str(result.inserted_id)