
from datetime import datetime, timezone

from app.config.database import get_database


def get_recruiter_collection():
    return get_database()["recruiter_profiles"]


def serialize_recruiter(profile):
    if profile is None:
        return None

    return {
        "id": str(profile["_id"]),
        "user_id": str(profile["user_id"]),
        "full_name": profile.get("full_name", ""),
        "company_name": profile.get("company_name", ""),
        "designation": profile.get("designation", ""),
        "company_website": profile.get("company_website"),
        "company_description": profile.get("company_description"),
        "location": profile.get("location"),
        "contact_email": profile.get("contact_email"),
        "admin_notes": profile.get("admin_notes"),
        "verification_status": profile.get(
            "verification_status", "pending"
        )
    }


def create_recruiter_profile(user_id: str, profile_data):
    collection = get_recruiter_collection()

    existing = collection.find_one({"user_id": user_id})

    if existing:
        return serialize_recruiter(existing)

    profile = {
        "user_id": user_id,
        "full_name": profile_data.full_name,
        "company_name": profile_data.company_name,
        "designation": profile_data.designation,
        "company_website": (
            str(profile_data.company_website)
            if profile_data.company_website else None
        ),
        "company_description": profile_data.company_description,
        "location": profile_data.location,
        "contact_email": profile_data.contact_email,
        "verification_status": "pending",
        "admin_notes": None,
        "created_at": datetime.now(timezone.utc),
        "verified_at": None
    }

    result = collection.insert_one(profile)
    profile["_id"] = result.inserted_id

    return serialize_recruiter(profile)


def get_recruiter_profile(user_id: str):
    profile = get_recruiter_collection().find_one({
        "user_id": user_id
    })

    return serialize_recruiter(profile)


def update_recruiter_profile(user_id: str, profile_data):
    collection = get_recruiter_collection()

    existing = collection.find_one({"user_id": user_id})

    if not existing:
        return None

    update_fields = {
        "full_name": profile_data.full_name,
        "company_name": profile_data.company_name,
        "designation": profile_data.designation,
        "company_website": (
            str(profile_data.company_website)
            if profile_data.company_website else None
        ),
        "company_description": profile_data.company_description,
        "location": profile_data.location,
        "contact_email": profile_data.contact_email
    }

    # Any profile change requires fresh admin verification.
    update_fields["verification_status"] = "pending"
    update_fields["verified_at"] = None
    update_fields["admin_notes"] = None

    collection.update_one(
        {"user_id": user_id},
        {"$set": update_fields}
    )

    updated = collection.find_one({"user_id": user_id})

    return serialize_recruiter(updated)
