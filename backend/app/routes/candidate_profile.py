
from fastapi import APIRouter, Depends, HTTPException

from app.schemas.candidate import (
    CandidateProfileResponse,
    CandidateProfileUpdate
)

from app.services.candidate_profile_service import (
    get_candidate_profile,
    update_candidate_profile
)

from app.utils.security import get_current_user

router = APIRouter(
    prefix="/profile",
    tags=["Candidate Profile"]
)


def require_candidate(
    current_user: dict = Depends(get_current_user)
):

    if current_user.get("role") != "candidate":
        raise HTTPException(
            status_code=403,
            detail="Candidate access required"
        )

    return current_user


@router.get(
    "/me",
    response_model=CandidateProfileResponse
)
def get_my_profile(
    current_user: dict = Depends(require_candidate)
):

    user_id = str(current_user["_id"])

    return get_candidate_profile(user_id)


@router.put(
    "/me",
    response_model=CandidateProfileResponse
)
def update_my_profile(
    profile_data: CandidateProfileUpdate,
    current_user: dict = Depends(require_candidate)
):

    user_id = str(current_user["_id"])

    return update_candidate_profile(
        user_id,
        profile_data
    )
