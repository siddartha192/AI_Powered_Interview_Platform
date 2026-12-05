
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
    users = get_user_collection()

    recruiter_count = users.count_documents({
        "role": "recruiter"
    })

    candidate_count = users.count_documents({
        "role": "candidate"
    })

    admin_count = users.count_documents({
        "role": "admin"
    })

    return {
        "total_users": users.count_documents({}),
        "total_candidates": candidate_count,
        "total_recruiters": recruiter_count,
        "total_admins": admin_count,
        "active_users": users.count_documents({
            "is_active": True
        }),
        "inactive_users": users.count_documents({
            "is_active": False
        })
    }
