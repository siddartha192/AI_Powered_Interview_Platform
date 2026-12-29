
from fastapi import APIRouter, Depends

from app.utils.security import require_role

from app.schemas.performance_report import (
    PerformanceReportResponse
)

from app.services.performance_report_service import (
    get_candidate_performance_report
)


router = APIRouter(
    prefix="/performance-reports",
    tags=["Candidate Performance Reports"]
)


@router.get(
    "/me",
    response_model=PerformanceReportResponse
)
def read_my_performance_report(
    current_user: dict = Depends(
        require_role("candidate")
    )
):

    user_id = str(current_user["_id"])

    return get_candidate_performance_report(user_id)
