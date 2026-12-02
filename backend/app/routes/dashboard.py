from fastapi import APIRouter, Depends

from app.utils.security import get_current_user
from app.services.dashboard_service import (
    get_candidate_dashboard
)

router = APIRouter(
    prefix="/dashboard",
    tags=["Candidate Dashboard"]
)


@router.get("/candidate")
def candidate_dashboard(
    current_user: dict = Depends(get_current_user)
):
    user_id = str(current_user["_id"])

    return get_candidate_dashboard(user_id)