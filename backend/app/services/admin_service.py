
import app.config.database as database_module
from bson import ObjectId


def get_user_collection():
    database = database_module.get_database()
    return database["users"]


def get_all_users():
    collection = get_user_collection()

    users = collection.find(
        {},
        {
            "password": 0,
            "password_hash": 0,
            "hashed_password": 0
        }
    ).sort("created_at", -1)

    result = []

    for user in users:
        result.append({
            "id": str(user["_id"]),
            "full_name": user.get("full_name") or user.get("name"),
            "email": user.get("email"),
            "role": user.get("role", "candidate"),
            "is_active": user.get("is_active", True),
            "created_at": user.get("created_at")
        })

    return result


def update_user_status(user_id, is_active):
    if not ObjectId.is_valid(user_id):
        return None

    collection = get_user_collection()

    result = collection.update_one(
        {"_id": ObjectId(user_id)},
        {
            "$set": {
                "is_active": is_active
            }
        }
    )

    if result.matched_count == 0:
        return None

    return {
        "user_id": user_id,
        "is_active": is_active
    }



def get_platform_statistics():
    database = database_module.get_database()

    users = database["users"]
    recruiters = database["recruiter_profiles"]
    jobs = database["job_posts"]
    applications = database["job_applications"]
    interviews = database["interview_sessions"]
    submissions = database["coding_submissions"]

    return {
        "total_users": users.count_documents({}),

        "total_candidates": users.count_documents({
            "role": "candidate"
        }),

        "total_recruiters": users.count_documents({
            "role": "recruiter"
        }),

        "total_admins": users.count_documents({
            "role": "admin"
        }),

        "active_users": users.count_documents({
            "is_active": {"$ne": False}
        }),

        "inactive_users": users.count_documents({
            "is_active": False
        }),

        "pending_recruiters": recruiters.count_documents({
            "verification_status": "pending"
        }),

        "verified_recruiters": recruiters.count_documents({
            "verification_status": "verified"
        }),

        "rejected_recruiters": recruiters.count_documents({
            "verification_status": "rejected"
        }),

        "total_jobs": jobs.count_documents({}),

        "open_jobs": jobs.count_documents({
            "status": "open"
        }),

        "closed_jobs": jobs.count_documents({
            "status": "closed"
        }),

        "total_applications": applications.count_documents({}),

        "total_interviews": interviews.count_documents({}),

        "completed_interviews": interviews.count_documents({
            "status": "completed"
        }),

        "total_coding_submissions": submissions.count_documents({})
    }

