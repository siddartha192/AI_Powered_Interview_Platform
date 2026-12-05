
from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user

from app.services.recruiter_verification_service import (
    get_pending_recruiters,
    update_recruiter_verification
)

from app.schemas.recruiter_verification import (
    RecruiterVerificationUpdate
)

router = APIRouter(
    prefix="/admin/recruiters",
    tags=["Admin - Recruiter Verification"]
)


def require_admin(current_user):
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return current_user


@router.get("/pending")
def pending_recruiters(
    current_user: dict = Depends(get_current_user)
):
    require_admin(current_user)

    return get_pending_recruiters()


@router.patch("/{user_id}/verification")
def verify_recruiter(
    user_id: str,
    request: RecruiterVerificationUpdate,
    current_user: dict = Depends(get_current_user)
):
    require_admin(current_user)

    try:
        result = update_recruiter_verification(
            user_id,
            request.status,
            request.admin_notes
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Recruiter profile or recruiter account not found"
        )

    return {
        "message": "Recruiter verification updated successfully",
        "data": result
    }
