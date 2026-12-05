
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


@router.get("/pending")
def pending_recruiters(
    current_user=Depends(get_current_user)
):
    require_admin(current_user)

    return get_pending_recruiters()


@router.patch("/{user_id}/verification")
def verify_recruiter(
    user_id: str,
    request: RecruiterVerificationUpdate,
    current_user=Depends(get_current_user)
):
    require_admin(current_user)

    result = update_recruiter_verification(
        user_id,
        request.status,
        request.admin_notes
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Recruiter profile not found"
        )

    return {
        "message": "Recruiter verification updated",
        "data": result
    }
