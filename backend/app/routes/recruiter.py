from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user
from app.schemas.recruiter import RecruiterProfileUpdate

from app.services.recruiter_service import (
    get_recruiter_profile,
    create_or_update_recruiter_profile,
    serialize_recruiter_profile
)

router = APIRouter(
    prefix="/recruiter",
    tags=["Recruiter"]
)


def verify_recruiter(current_user):

    if current_user.get("role") != "recruiter":
        raise HTTPException(
            status_code=403,
            detail="Recruiter access required"
        )


@router.put("/profile")
def update_recruiter_profile(
    request: RecruiterProfileUpdate,
    current_user: dict = Depends(get_current_user)
):

    verify_recruiter(current_user)

    profile_id = create_or_update_recruiter_profile(
        str(current_user["_id"]),
        request
    )

    return {
        "message": "Recruiter profile saved successfully",
        "profile_id": profile_id
    }


@router.get("/profile/me")
def read_recruiter_profile(
    current_user: dict = Depends(get_current_user)
):

    verify_recruiter(current_user)

    profile = get_recruiter_profile(
        str(current_user["_id"])
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Recruiter profile not found"
        )

    return serialize_recruiter_profile(profile)