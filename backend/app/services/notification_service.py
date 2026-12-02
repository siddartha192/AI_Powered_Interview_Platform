from datetime import datetime, timezone
from bson import ObjectId

import app.config.database as database_module


def get_notification_collection():
    return database_module.database["notifications"]


def create_notification(
    user_id,
    notification_type,
    title,
    message,
    related_id=None
):

    notification = {
        "user_id": user_id,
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


def get_user_notifications(user_id, unread_only=False):

    query = {"user_id": user_id}

    if unread_only:
        query["is_read"] = False

    notifications = get_notification_collection().find(
        query
    ).sort("created_at", -1).limit(100)

    return [
        {
            "id": str(notification["_id"]),
            "type": notification["type"],
            "title": notification["title"],
            "message": notification["message"],
            "related_id": notification.get("related_id"),
            "is_read": notification["is_read"],
            "created_at": notification["created_at"]
        }
        for notification in notifications
    ]


def mark_notification_as_read(notification_id, user_id):

    if not ObjectId.is_valid(notification_id):
        return False

    result = get_notification_collection().update_one(
        {
            "_id": ObjectId(notification_id),
            "user_id": user_id
        },
        {
            "$set": {
                "is_read": True
            }
        }
    )

    return result.matched_count > 0


def get_unread_notification_count(user_id):

    return get_notification_collection().count_documents({
        "user_id": user_id,
        "is_read": False
    })