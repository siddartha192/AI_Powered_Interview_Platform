
from fastapi import APIRouter, Depends

from app.utils.security import require_role

from app.schemas.dashboard import CandidateDashboardResponse

from app.services.dashboard_service import (
    get_candidate_dashboard
)


router = APIRouter(
    prefix="/dashboard",
    tags=["Candidate Dashboard"]
)


@router.get(
    "/candidate",
    response_model=CandidateDashboardResponse
)
def candidate_dashboard(
    current_user: dict = Depends(require_role("candidate"))
):

    user_id = str(current_user["_id"])

    return get_candidate_dashboard(user_id)
