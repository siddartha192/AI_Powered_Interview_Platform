
from datetime import datetime, timezone

import app.config.database as database_module


def get_recruiter_collection():
    return database_module.database["recruiter_profiles"]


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
    collection = get_recruiter_collection()

    result = collection.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "verification_status": verification_status,
                "admin_notes": admin_notes,
                "verified_at": (
                    datetime.now(timezone.utc)
                    if verification_status == "verified"
                    else None
                )
            }
        }
    )

    if result.matched_count == 0:
        return None

    return {
        "user_id": user_id,
        "verification_status": verification_status,
        "admin_notes": admin_notes
    }
