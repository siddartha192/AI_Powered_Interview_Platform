
from datetime import datetime, timezone

from bson import ObjectId

import app.config.database as database_module


ALLOWED_VERIFICATION_STATUSES = {
    "verified",
    "rejected"
}


def get_recruiter_collection():
    database = database_module.get_database()
    return database["recruiter_profiles"]


def get_pending_recruiters():

    collection = get_recruiter_collection()

    recruiters = collection.find({
        "verification_status": "pending"
    }).sort("created_at", -1)

    result = []

    for recruiter in recruiters:
        result.append({
            "id": str(recruiter["_id"]),
            "user_id": recruiter.get("user_id"),
            "company_name": recruiter.get("company_name"),
            "designation": recruiter.get("designation"),
            "contact_email": recruiter.get("contact_email"),
            "verification_status": recruiter.get(
                "verification_status",
                "pending"
            )
        })

    return result


def update_recruiter_verification(
    user_id,
    verification_status,
    admin_notes=None
):

    if verification_status not in ALLOWED_VERIFICATION_STATUSES:
        raise ValueError("Invalid recruiter verification status")

    if not ObjectId.is_valid(user_id):
        return None

    database = database_module.get_database()

    users_collection = database["users"]
    recruiter_collection = database["recruiter_profiles"]

    # Confirm that the target account exists and is a recruiter.
    user = users_collection.find_one({
        "_id": ObjectId(user_id),
        "role": "recruiter"
    })

    if not user:
        return None

    current_time = datetime.now(timezone.utc)

    update_fields = {
        "verification_status": verification_status,
        "admin_notes": admin_notes,
        "verified_at": (
            current_time
            if verification_status == "verified"
            else None
        )
    }

    result = recruiter_collection.update_one(
        {"user_id": user_id},
        {"$set": update_fields}
    )

    if result.matched_count == 0:
        return None

    return {
        "user_id": user_id,
        "verification_status": verification_status,
        "admin_notes": admin_notes
    }
