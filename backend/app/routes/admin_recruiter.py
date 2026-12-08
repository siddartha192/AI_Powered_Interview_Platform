from fastapi import APIRouter, Depends, status

from app.schemas.admin_recruiter import (
    AdminRecruiterCreate,
    AdminRecruiterResponse
)

from app.services.admin_recruiter_service import (
    create_recruiter_account
)

from app.utils.security import require_role


router = APIRouter(
    prefix="/admin/recruiters",
    tags=["Admin - Recruiter Management"]
)


@router.post(
    "",
    response_model=AdminRecruiterResponse,
    status_code=status.HTTP_201_CREATED
)
def create_recruiter(
    recruiter_data: AdminRecruiterCreate,
    current_admin: dict = Depends(require_role("admin"))
):

    return create_recruiter_account(
        recruiter_data.model_dump()
    )