import logging

from fastapi import APIRouter, Depends, HTTPException
from pymongo.errors import ConnectionFailure

from app.utils.security import (
    get_current_user,
    require_role
)

from app.schemas.interview import (
    InterviewSessionRequest,
    InterviewAnswerRequest
)

from app.services.interview_session_service import (
    create_interview_session,
    get_user_sessions,
    get_user_session
)

from app.services.interview_answer_service import (
    get_next_unanswered_question,
    submit_interview_answer,
    complete_interview_session,
    generate_interview_report
)

from app.services.skill_profile_service import (
    build_candidate_skill_profile
)

from app.services.notification_service import (
    create_notification
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/interviews",
    tags=["Interviews"]
)


def require_candidate(current_user: dict):
    if current_user.get("role") != "candidate":
        raise HTTPException(
            status_code=403,
            detail="Only candidates can access interview sessions"
        )

    return current_user


@router.post("/sessions")
def create_session(
    request: InterviewSessionRequest,
    current_user: dict = Depends(get_current_user)
):
    require_candidate(current_user)

    try:
        session = create_interview_session(
            current_user,
            request
        )

        return {
            "message": "Interview session created successfully",
            "session": session
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except ConnectionFailure:
        # Let main.py's database exception handler return HTTP 503.
        raise

    except Exception:
        logger.exception("Failed to create interview session")

        raise HTTPException(
            status_code=500,
            detail="Unable to create interview session"
        )


@router.get("/sessions")
def list_sessions(
    current_user: dict = Depends(get_current_user)
):
    require_candidate(current_user)

    sessions = get_user_sessions(
        str(current_user["_id"])
    )

    return {
        "total": len(sessions),
        "sessions": sessions
    }


@router.get("/sessions/{session_id}")
def get_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    require_candidate(current_user)

    session = get_user_session(
        session_id,
        str(current_user["_id"])
    )

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Interview session not found"
        )

    return session


@router.get("/sessions/{session_id}/next-question")
def get_next_question(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    require_candidate(current_user)

    question = get_next_unanswered_question(
        session_id,
        str(current_user["_id"])
    )

    if not question:
        raise HTTPException(
            status_code=404,
            detail="No unanswered question found"
        )

    return question


@router.post("/sessions/{session_id}/answers")
def submit_answer(
    session_id: str,
    request: InterviewAnswerRequest,
    current_user: dict = Depends(get_current_user)
):
    require_candidate(current_user)

    answer, error = submit_interview_answer(
        session_id=session_id,
        user_id=str(current_user["_id"]),
        question_id=request.question_id,
        answer_text=request.answer_text
    )

    if error:
        if "already" in error.lower():
            status_code = 409
        elif "not found" in error.lower():
            status_code = 404
        else:
            status_code = 400

        raise HTTPException(
            status_code=status_code,
            detail=error
        )

    return {
        "message": "Answer submitted and evaluated successfully",
        "result": answer
    }


@router.post("/sessions/{session_id}/complete")
def complete_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    require_candidate(current_user)

    user_id = str(current_user["_id"])

    # Check whether this session was already completed.
    existing_session = get_user_session(
        session_id,
        user_id
    )

    if not existing_session:
        raise HTTPException(
            status_code=404,
            detail="Interview session not found"
        )

    was_already_completed = bool(
        existing_session.get("completed_at")
    )

    result, error = complete_interview_session(
        session_id,
        user_id
    )

    if error:
        status_code = (
            404 if "not found" in error.lower()
            else 400
        )

        raise HTTPException(
            status_code=status_code,
            detail=error
        )

    # Refresh the candidate's skill profile after completion.
    try:
        build_candidate_skill_profile(user_id)

    except Exception:
        logger.exception(
            "Interview completed, but skill profile update failed"
        )

    # Send a notification only on the first completion.
    if not was_already_completed:
        try:
            create_notification(
                user_id=user_id,
                notification_type="interview_completed",
                title="Interview Completed",
                message=(
                    "Your mock interview has been completed. "
                    "Your performance report is now available."
                )
            )

        except Exception:
            logger.exception(
                "Interview completed, but notification could not be sent"
            )

    return result


@router.get("/sessions/{session_id}/report")
def get_interview_report(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    require_candidate(current_user)

    report = generate_interview_report(
        session_id,
        str(current_user["_id"])
    )

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Interview session not found"
        )

    return report
