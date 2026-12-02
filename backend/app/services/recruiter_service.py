from datetime import datetime, timezone
from bson import ObjectId

import app.config.database as database_module


def get_recruiter_collection():
    return database_module.database["recruiter_profiles"]


def get_recruiter_profile(user_id):
    return get_recruiter_collection().find_one({
        "user_id": user_id
    })


def create_or_update_recruiter_profile(user_id, profile_data):

    collection = get_recruiter_collection()

    existing_profile = collection.find_one({
        "user_id": user_id
    })

    profile_data = profile_data.model_dump(mode="json")

    profile_data["updated_at"] = datetime.now(timezone.utc)

    if existing_profile:
        collection.update_one(
            {"user_id": user_id},
            {"$set": profile_data}
        )

        return str(existing_profile["_id"])

    profile_data["user_id"] = user_id
    profile_data["verification_status"] = "pending"
    profile_data["created_at"] = datetime.now(timezone.utc)

    result = collection.insert_one(profile_data)

    return str(result.inserted_id)


def serialize_recruiter_profile(profile):

    if not profile:
        return None

    return {
        "id": str(profile["_id"]),
        "user_id": profile["user_id"],
        "full_name": profile["full_name"],
        "company_name": profile["company_name"],
        "designation": profile["designation"],
        "company_website": profile.get("company_website"),
        "company_description": profile.get(
            "company_description"
        ),
        "location": profile.get("location"),
        "contact_email": profile.get("contact_email"),
        "verification_status": profile.get(
            "verification_status", "pending"
        )
    }