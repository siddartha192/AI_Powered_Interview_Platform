from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user

from app.services.skill_profile_service import (
    build_candidate_skill_profile,
    get_candidate_skill_profile
)


router = APIRouter(
    prefix="/skill-profile",
    tags=["Candidate Skill Profile"]
)


@router.post("/rebuild")
def rebuild_skill_profile(
    current_user: dict = Depends(get_current_user)
):

    profile = build_candidate_skill_profile(
        str(current_user["_id"])
    )

    return {

        "message": "Candidate skill profile updated successfully",

        "profile": profile
    }


@router.get("/me")
def get_my_skill_profile(
    current_user: dict = Depends(get_current_user)
):

    profile = get_candidate_skill_profile(
        str(current_user["_id"])
    )

    if not profile:

        raise HTTPException(
            status_code=404,
            detail="Skill profile not found. Rebuild it first."
        )

    return profile