
from datetime import datetime, timezone

from fastapi import HTTPException
from pymongo import ReturnDocument

from app.config.database import get_database


def get_profile_collection():

    db = get_database()

    return db["candidate_profiles"]


def serialize_candidate_profile(profile):

    if profile is None:
        return None

    profile["_id"] = str(profile["_id"])

    return profile


def get_candidate_profile(user_id: str):

    collection = get_profile_collection()

    profile = collection.find_one({
        "user_id": user_id
    })

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Candidate profile not found"
        )

    return serialize_candidate_profile(profile)


def update_candidate_profile(
    user_id: str,
    profile_data
):

    collection = get_profile_collection()

    update_data = profile_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if "experience_years" in profile_data.model_fields_set:
        update_data["experience_years"] = profile_data.experience_years

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No profile update data provided"
        )

    # Prevent users from changing ownership or system fields.
    protected_fields = {
        "_id",
        "user_id",
        "created_at",
        "updated_at"
    }

    for field in protected_fields:
        update_data.pop(field, None)

    current_time = datetime.now(timezone.utc)

    profile = collection.find_one_and_update(
        {"user_id": user_id},
        {
            "$set": {
                **update_data,
                "updated_at": current_time
            },
            "$setOnInsert": {
                "user_id": user_id,
                "created_at": current_time
            }
        },
        upsert=True,
        return_document=ReturnDocument.AFTER
    )

    return serialize_candidate_profile(profile)
