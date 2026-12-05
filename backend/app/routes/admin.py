
from fastapi import APIRouter, Depends, HTTPException, status

from app.utils.security import get_current_user
from app.services.admin_service import (
    get_all_users,
    update_user_status,
    get_platform_statistics
)

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


def require_admin(current_user):
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )


@router.get("/dashboard")
def admin_dashboard(
    current_user=Depends(get_current_user)
):
    require_admin(current_user)

    return get_platform_statistics()


@router.get("/users")
def list_users(
    current_user=Depends(get_current_user)
):
    require_admin(current_user)

    return get_all_users()


@router.patch("/users/{user_id}/status")
def change_user_status(
    user_id: str,
    is_active: bool,
    current_user=Depends(get_current_user)
):
    require_admin(current_user)

    result = update_user_status(user_id, is_active)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "message": "User status updated successfully",
        "data": result
    }
