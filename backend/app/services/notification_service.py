
from datetime import datetime, timezone

from bson import ObjectId

from app.config.database import get_database


def get_notification_collection():
    database = get_database()
    return database["notifications"]


def create_notification(
    user_id: str,
    notification_type: str,
    title: str,
    message: str,
    related_id: str = None
):
    notification = {
        "user_id": str(user_id),
        "type": notification_type,
        "title": title,
        "message": message,
        "related_id": related_id,
        "is_read": False,
        "created_at": datetime.now(timezone.utc)
    }

    result = get_notification_collection().insert_one(
        notification
    )

    return str(result.inserted_id)


def get_user_notifications(user_id: str, unread_only: bool = False):

    query = {
        "user_id": str(user_id)
    }

    if unread_only:
        query["is_read"] = False

    notifications = get_notification_collection().find(
        query
    ).sort("created_at", -1).limit(100)

    return [
        {
            "id": str(notification["_id"]),
            "type": notification.get("type", "general"),
            "title": notification.get("title", ""),
            "message": notification.get("message", ""),
            "related_id": notification.get("related_id"),
            "is_read": notification.get("is_read", False),
            "created_at": notification["created_at"]
        }
        for notification in notifications
    ]


def mark_notification_as_read(notification_id: str, user_id: str):

    if not ObjectId.is_valid(notification_id):
        return False

    result = get_notification_collection().update_one(
        {
            "_id": ObjectId(notification_id),
            "user_id": str(user_id)
        },
        {
            "$set": {
                "is_read": True
            }
        }
    )

    return result.matched_count > 0


def get_unread_notification_count(user_id: str):

    return get_notification_collection().count_documents({
        "user_id": str(user_id),
        "is_read": False
    })


def mark_all_notifications_as_read(user_id: str):

    result = get_notification_collection().update_many(
        {
            "user_id": str(user_id),
            "is_read": False
        },
        {
            "$set": {
                "is_read": True
            }
        }
    )

    return result.modified_count