
from fastapi import APIRouter, Depends

from app.utils.security import (
    get_current_user,
    require_role
)

router = APIRouter(
    prefix="/account",
    tags=["Account"]
)


# Get currently logged-in user's account
@router.get("/me")
def get_my_account(
    current_user: dict = Depends(get_current_user)
):
    return {
        "message": "Account retrieved successfully",
        "user": current_user
    }


# Recruiter-only endpoint
@router.get("/recruiter-area")
def recruiter_area(
    current_user: dict = Depends(
        require_role("recruiter")
    )
):
    return {
        "message": "Welcome to the recruiter dashboard",
        "user": current_user
    }


# Admin-only endpoint
@router.get("/admin-area")
def admin_area(
    current_user: dict = Depends(
        require_role("admin")
    )
):
    return {
        "message": "Welcome to the admin dashboard",
        "user": current_user
    }
