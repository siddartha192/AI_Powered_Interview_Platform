from fastapi import APIRouter, Depends, HTTPException

from app.schemas.preparation_plan import PreparationPlanRequest, PreparationPlanResponse
from app.services.preparation_plan_service import build_preparation_plan
from app.utils.security import require_role

router = APIRouter(prefix="/preparation-plans", tags=["Preparation Plans"])


@router.post("/generate", response_model=PreparationPlanResponse)
def generate_preparation_plan(
    request: PreparationPlanRequest,
    current_user: dict = Depends(require_role("candidate")),
):
    try:
        return build_preparation_plan(str(current_user["_id"]), request)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
