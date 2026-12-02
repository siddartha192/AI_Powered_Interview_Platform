from fastapi import APIRouter, Depends

from app.utils.security import (
    get_current_user,
    require_role
)

router = APIRouter(
    prefix="/profile",
    tags=["Profile"]
)

@router.get("/me")
def get_my_profile(
    current_user: dict = Depends(get_current_user)
):
    return{
        "message": "Profile retrieved successfully",
        "user": current_user
    }

@router.get("/recruiter-area")
def recuriter_area(
    current_user: dict = Depends(
        require_role("recuiter")
    )
):
    return {
        "message": "Welcome to the recuiter dashboard",
        "user": current_user
    }

@router.get("/admin_area")
def admin_area(
    current_user: dict = Depends(
        require_role("admin")
    )
):
    return {
        "message": "Welcome to the admin dashboard",
        "user": current_user
    }