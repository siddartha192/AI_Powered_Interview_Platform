from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user

from app.services.recruiter_service import (
    get_recruiter_profile
)

from app.services.recruiter_dashboard_service import (
    get_recruiter_dashboard
)

router = APIRouter(
    prefix="/recruiter/dashboard",
    tags=["Recruiter Dashboard"]
)


@router.get("/")
def read_recruiter_dashboard(
    current_user: dict = Depends(get_current_user)
):

    if current_user.get("role") != "recruiter":
        raise HTTPException(
            status_code=403,
            detail="Recruiter access required"
        )

    profile = get_recruiter_profile(
        str(current_user["_id"])
    )

    if not profile or profile.get("verification_status") != "verified":
        raise HTTPException(
            status_code=403,
            detail="Verified recruiter access required"
        )

    return get_recruiter_dashboard(
        str(current_user["_id"])
    )