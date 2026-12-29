
from fastapi import APIRouter, Depends, HTTPException, Query

from app.utils.security import get_current_user

from app.schemas.notification import NotificationResponse

from app.services.notification_service import (
    get_user_notifications,
    mark_notification_as_read,
    get_unread_notification_count,
    mark_all_notifications_as_read
)


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


@router.get(
    "/my",
    response_model=list[NotificationResponse]
)
def read_my_notifications(
    unread_only: bool = Query(default=False),
    current_user: dict = Depends(get_current_user)
):
    user_id = str(current_user["_id"])

    return get_user_notifications(
        user_id,
        unread_only
    )


@router.get("/unread-count")
def read_unread_count(
    current_user: dict = Depends(get_current_user)
):
    user_id = str(current_user["_id"])

    return {
        "unread_count": get_unread_notification_count(user_id)
    }


@router.patch("/read-all")
def mark_all_as_read(
    current_user: dict = Depends(get_current_user)
):
    user_id = str(current_user["_id"])

    updated_count = mark_all_notifications_as_read(user_id)

    return {
        "message": "All notifications marked as read",
        "updated_count": updated_count
    }


@router.patch("/{notification_id}/read")
def mark_as_read(
    notification_id: str,
    current_user: dict = Depends(get_current_user)
):
    updated = mark_notification_as_read(
        notification_id,
        str(current_user["_id"])
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    return {
        "message": "Notification marked as read"
    }
