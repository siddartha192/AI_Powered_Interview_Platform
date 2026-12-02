from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user
from app.services.coding_submission_service import (
    get_my_submissions,
    get_submission_by_id
)

router = APIRouter(
    prefix="/coding/submissions",
    tags=["Coding Submissions"]
)


@router.get("/my")
def read_my_submissions(
    current_user: dict = Depends(get_current_user)
):
    user_id = str(current_user["_id"])

    return get_my_submissions(user_id)


@router.get("/{submission_id}")
def read_submission(
    submission_id: str,
    current_user: dict = Depends(get_current_user)
):
    user_id = str(current_user["_id"])

    submission = get_submission_by_id(
        submission_id,
        user_id
    )

    if not submission:
        raise HTTPException(
            status_code=404,
            detail="Submission not found"
        )

    return submission