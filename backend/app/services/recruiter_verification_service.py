
from datetime import datetime, timezone

from bson import ObjectId

import app.config.database as database_module

import logging

from app.services.notification_service import create_notification

logger = logging.getLogger(__name__)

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
            "full_name": recruiter.get("full_name"),
            "company_website": recruiter.get("company_website"),
            "company_description": recruiter.get("company_description"),
            "location": recruiter.get("location"),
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

    user = users_collection.find_one({
        "_id": ObjectId(user_id),
        "role": "recruiter"
    })

    if not user:
        return None

    profile = recruiter_collection.find_one({
        "user_id": user_id
    })

    if not profile:
        return None

    current_time = datetime.now(timezone.utc)

    result = recruiter_collection.update_one(
        {
            "user_id": user_id,
            "verification_status": "pending"
        },
        {
            "$set": {
                "verification_status": verification_status,
                "admin_notes": admin_notes,
                "verified_at": (
                    current_time
                    if verification_status == "verified"
                    else None
                ),
                "updated_at": current_time
            }
        }
    )

    if result.matched_count == 0:
        raise ValueError(
            "Only pending recruiter profiles can be reviewed."
        )

    if verification_status == "verified":
        notification_title = "Recruiter Verification Approved"

        notification_message = (
            "Your recruiter profile has been approved. "
            "You can now publish jobs and manage applications "
            "while your account remains active and verified."
        )
    else:
        notification_title = "Recruiter Verification Rejected"

        notification_message = (
            "Your recruiter profile verification was declined. "
            "Please review your company profile and submit it again."
        )

    try:
        create_notification(
            user_id=user_id,
            notification_type=f"recruiter_{verification_status}",
            title=notification_title,
            message=notification_message,
            related_id=str(profile["_id"])
        )

    except Exception:
        logger.exception(
            "Failed to create recruiter verification notification"
        )

    return {
        "user_id": user_id,
        "verification_status": verification_status,
        "admin_notes": admin_notes
    }

