from fastapi import APIRouter, Depends, HTTPException, Query

from app.utils.security import get_current_user
from app.schemas.coding_question import CodingQuestionCreate

from app.services.coding_question_service import (
    create_coding_question,
    get_coding_questions,
    get_coding_question_by_id
)

router = APIRouter(
    prefix="/coding/questions",
    tags=["Coding Questions"]
)


@router.post("/")
def create_question(
    request: CodingQuestionCreate,
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only administrators can create questions"
        )

    if request.difficulty.lower() not in [
        "easy", "medium", "hard"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Invalid difficulty"
        )

    question_id = create_coding_question(
        request,
        str(current_user["_id"])
    )

    return {
        "message": "Coding question created",
        "question_id": question_id
    }


@router.get("/")
def list_questions(
    difficulty: str = Query(default=None),
    current_user: dict = Depends(get_current_user)
):
    return get_coding_questions(difficulty)


@router.get("/{question_id}")
def read_question(
    question_id: str,
    current_user: dict = Depends(get_current_user)
):
    question = get_coding_question_by_id(question_id)

    if not question:
        raise HTTPException(
            status_code=404,
            detail="Coding question not found"
        )

    return question