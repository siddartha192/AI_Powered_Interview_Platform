from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user
from app.schemas.coding_evaluation import CodingEvaluationRequest
from app.services.coding_evaluation_service import (
    evaluate_test_cases
)

router = APIRouter(
    prefix="/coding-evaluation",
    tags=["Coding Evaluation"]
)


@router.post("/evaluate")
def evaluate_code(
    request: CodingEvaluationRequest,
    current_user: dict = Depends(get_current_user)
):
    # Temporary placeholder test cases.
    # Replace these with test cases retrieved
    # from the database using question_id.

    test_cases = [
        {
            "input": "2 3",
            "expected_output": "5",
            "marks": 20
        },
        {
            "input": "10 20",
            "expected_output": "30",
            "marks": 20
        },
        {
            "input": "-5 5",
            "expected_output": "0",
            "marks": 20
        },
        {
            "input": "0 0",
            "expected_output": "0",
            "marks": 20
        },
        {
            "input": "100 200",
            "expected_output": "300",
            "marks": 20
        }
    ]

    try:
        return evaluate_test_cases(
            test_cases,
            request.actual_outputs
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )