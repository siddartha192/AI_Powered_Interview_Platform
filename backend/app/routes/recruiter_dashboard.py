
from fastapi import APIRouter, Depends

from app.utils.security import require_verified_recruiter

from app.services.recruiter_dashboard_service import (
    get_recruiter_dashboard
)

router = APIRouter(
    prefix="/recruiter/dashboard",
    tags=["Recruiter Dashboard"]
)


@router.get("/")
def read_recruiter_dashboard(
    current_user: dict = Depends(require_verified_recruiter)
):
    return get_recruiter_dashboard(
        str(current_user["_id"])
    )
