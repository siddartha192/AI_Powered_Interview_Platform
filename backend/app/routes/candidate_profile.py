from fastapi import APIRouter, Depends

from app.schemas.candidate import(
    CandidateProfileResponse,
    CandidateProfileUpdate
)

from app.services.candidate_profile_service import(
    get_candidate_profile,
    update_candidate_profile
)

from app.utils.security import get_current_user

router = APIRouter(
    prefix="/profile",
    tags=["Candidate Profile"]
)

@router.get(
    "/me",
    response_model=CandidateProfileResponse
)
def get_my_profile(
    current_user: dict = Depends(get_current_user)
):
    user_id = str(current_user)
    return get_candidate_profile(user_id)


@router.put(
    "/me",
    response_model=CandidateProfileResponse
)
def update_my_profile(
    profile_data: CandidateProfileUpdate,
    current_user: dict = Depends(get_current_user)

):
    user_id = str(current_user["_id"])
    return update_candidate_profile(user_id, profile_data)