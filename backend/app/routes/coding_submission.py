import logging

from fastapi import APIRouter, Depends, HTTPException
import httpx
from app.utils.security import get_current_user

from app.services.coding_submission_service import (
    get_my_submissions,
    get_submission_by_id
)


from app.schemas.coding_submission import (
    CodingSubmissionRequest
)

from app.services.coding_question_service import (
    get_question_for_evaluation
)

from app.services.coding_submission_evaluation_service import (
    evaluate_submission
)

from app.services.coding_submission_persistence_service import (
    save_coding_submission
)

from app.services.skill_profile_service import (
    build_candidate_skill_profile
)

logger = logging.getLogger(__name__)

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


@router.post("/submit")
async def submit_coding_solution(
    request: CodingSubmissionRequest,
    current_user: dict = Depends(get_current_user)
):
    question = get_question_for_evaluation(
        request.question_id
    )

    if not question:
        raise HTTPException(
            status_code=404,
            detail="Coding question not found"
        )

    supported_languages = question.get(
        "supported_languages", []
    )

    if request.language.lower() not in [
        language.lower()
        for language in supported_languages
    ]:
        raise HTTPException(
            status_code=400,
            detail="Language not supported for this question"
        )

    try:
        evaluation = await evaluate_submission(
            source_code=request.source_code,
            language=request.language,
            question=question
        )

        submission_id = save_coding_submission(
            user_id=str(current_user["_id"]),
            question_id=request.question_id,
            language=request.language.lower(),
            source_code=request.source_code,
            evaluation=evaluation
        )

        try:
            build_candidate_skill_profile(str(current_user["_id"]))
        except Exception:
            logger.exception("Coding submission saved, but skill profile refresh failed")

        return {
            "message": "Coding submission evaluated",
            "submission_id": submission_id,
            "status": evaluation["status"],
            "score": evaluation["score"],
            "test_cases_passed": evaluation[
                "test_cases_passed"
            ],
            "total_test_cases": evaluation[
                "total_test_cases"
            ],
            "execution_time_ms": evaluation[
                "execution_time_ms"
            ],
            "memory_kb": evaluation["memory_kb"],
            "test_results": evaluation["test_results"]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Execution service timed out"
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Execution service unavailable"
        )