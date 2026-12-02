from datetime import datetime, timezone

from fastapi import HTTPException

from app.config.database import get_database


def get_parsed_resume_collection():

    db = get_database()

    return db["parsed_resumes"]


def save_parsed_resume(
    user_id: str,
    resume_id: str,
    extracted_text: str,
    information: dict
):

    collection = get_parsed_resume_collection()

    parsed_data = {
        "user_id": user_id,
        "resume_id": resume_id,
        "extracted_text": extracted_text,
        "information": information,
        "parsed_at": datetime.now(timezone.utc)
    }

    collection.update_one(
        {
            "resume_id": resume_id,
            "user_id": user_id
        },
        {
            "$set": parsed_data
        },
        upsert=True
    )

    saved_data = collection.find_one({
        "resume_id": resume_id,
        "user_id": user_id
    })

    saved_data["_id"] = str(saved_data["_id"])

    return saved_data


def get_parsed_resume(
    resume_id: str,
    user_id: str
):

    collection = get_parsed_resume_collection()

    parsed_resume = collection.find_one({
        "resume_id": resume_id,
        "user_id": user_id
    })

    if parsed_resume is None:

        raise HTTPException(
            status_code=404,
            detail="Parsed resume not found"
        )

    parsed_resume["_id"] = str(
        parsed_resume["_id"]
    )

    return parsed_resume