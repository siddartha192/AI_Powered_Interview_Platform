from fastapi import HTTPException
from pymongo import ReturnDocument

from app.config.database import get_database

def get_profile_collections():
    db = get_database()
    return db["candidate_profiles"]

def get_candidate_profile(user_id: str):
    collection = get_profile_collections()
    profile = collection.find_one({
        "user_id": user_id
    })

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Candidate profile not found"
        )
    profile["_id"] = str(profile["_id"])

    return profile

def update_candidate_profile(
        user_id: str,
        profile_data
):
    collection = get_profile_collections()

    update_data = profile_data.model_dump(
        exclude_unset = True,
        exclude_none = True
    )

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No profile update data provided"
        )

    profile = collection.find_one_and_update(
        {"user_id": user_id},
        {
            "$set": update_data,
            "$setOnInsert": {
                "user_id": user_id
            }
        },
        upsert=True,
        return_document=ReturnDocument.AFTER
    )

    profile["_id"] = str(profile["_id"])

    return profile