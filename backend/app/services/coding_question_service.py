from datetime import datetime, timezone
from bson import ObjectId

import app.config.database as database_module


def get_question_collection():
    return database_module.database["coding_questions"]


def create_coding_question(question_data, admin_id):
    collection = get_question_collection()

    question = question_data.model_dump()

    question["created_by"] = admin_id
    question["created_at"] = datetime.now(timezone.utc)
    question["updated_at"] = datetime.now(timezone.utc)

    result = collection.insert_one(question)

    return str(result.inserted_id)


def serialize_public_question(question):
    return {
        "id": str(question["_id"]),
        "title": question["title"],
        "description": question["description"],
        "difficulty": question["difficulty"],
        "topics": question.get("topics", []),
        "constraints": question.get("constraints", []),
        "supported_languages": question.get(
            "supported_languages", []
        ),
        "sample_test_cases": question.get(
            "sample_test_cases", []
        ),
        "starter_code": question.get("starter_code", {})
    }


def get_coding_questions(difficulty=None):
    collection = get_question_collection()

    query = {}

    if difficulty:
        query["difficulty"] = difficulty

    questions = collection.find(
        query,
        {
            "hidden_test_cases": 0
        }
    ).sort("created_at", -1)

    return [
        serialize_public_question(question)
        for question in questions
    ]


def get_coding_question_by_id(question_id):
    if not ObjectId.is_valid(question_id):
        return None

    question = get_question_collection().find_one({
        "_id": ObjectId(question_id)
    })

    if not question:
        return None

    return serialize_public_question(question)


def get_question_for_evaluation(question_id):
    if not ObjectId.is_valid(question_id):
        return None

    return get_question_collection().find_one({
        "_id": ObjectId(question_id)
    })