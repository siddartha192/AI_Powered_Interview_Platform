
from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user

from app.schemas.recruiter import (
    RecruiterProfileUpdate,
    RecruiterProfileResponse
)

from app.services.recruiter_service import (
    create_recruiter_profile,
    get_recruiter_profile,
    update_recruiter_profile
)


router = APIRouter(
    prefix="/recruiter",
    tags=["Recruiter Profile"]
)


def require_recruiter(current_user):
    if current_user.get("role") != "recruiter":
        raise HTTPException(
            status_code=403,
            detail="Recruiter access required"
        )

    return current_user


@router.post(
    "/profile",
    response_model=RecruiterProfileResponse,
    status_code=201
)
def create_profile(
    request: RecruiterProfileUpdate,
    current_user: dict = Depends(get_current_user)
):
    recruiter = require_recruiter(current_user)

    existing = get_recruiter_profile(str(recruiter["_id"]))

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Recruiter profile already exists"
        )

    return create_recruiter_profile(
        str(recruiter["_id"]),
        request
    )


@router.get(
    "/profile",
    response_model=RecruiterProfileResponse
)
def read_profile(
    current_user: dict = Depends(get_current_user)
):
    recruiter = require_recruiter(current_user)

    profile = get_recruiter_profile(str(recruiter["_id"]))

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Recruiter profile not found"
        )

    return profile


@router.put(
    "/profile",
    response_model=RecruiterProfileResponse
)
def edit_profile(
    request: RecruiterProfileUpdate,
    current_user: dict = Depends(get_current_user)
):
    recruiter = require_recruiter(current_user)

    profile = update_recruiter_profile(
        str(recruiter["_id"]),
        request
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Recruiter profile not found"
        )

    return profile
