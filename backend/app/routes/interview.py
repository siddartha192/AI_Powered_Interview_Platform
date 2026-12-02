from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user

from app.schemas.interview import (
    InterviewSessionRequest,
    InterviewAnswerRequest
)

from app.services.interview_answer_service import (
    get_next_unanswered_question
)

from app.services.interview_session_service import (
    create_interview_session,
    get_user_sessions,
    get_user_session
)

from app.services.interview_answer_service import (
    submit_interview_answer,
    complete_interview_session,
    generate_interview_report
)


router = APIRouter(
    prefix="/interviews",
    tags=["Interviews"]
)


# --------------------------------------------------
# AI MOCK INTERVIEW SESSION APIs
# --------------------------------------------------

@router.post("/sessions")
def create_session(
    request: InterviewSessionRequest,
    current_user: dict = Depends(get_current_user)
):
    session = create_interview_session(
        current_user,
        request
    )

    return {
        "message": "Interview session created successfully",
        "session": session
    }


@router.get("/sessions")
def list_sessions(
    current_user: dict = Depends(get_current_user)
):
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


# --------------------------------------------------
# ANSWER SUBMISSION AND EVALUATION APIs
# --------------------------------------------------

@router.post("/sessions/{session_id}/answers")
def submit_answer(
    session_id: str,
    request: InterviewAnswerRequest,
    current_user: dict = Depends(get_current_user)
):
    answer, error = submit_interview_answer(
        session_id=session_id,
        user_id=str(current_user["_id"]),
        question_id=request.question_id,
        answer_text=request.answer_text
    )

    if error:
        if "already" in error:
            status_code = 409
        elif "not found" in error:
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
    result, error = complete_interview_session(
        session_id,
        str(current_user["_id"])
    )

    if error:
        status_code = 404 if "not found" in error else 400

        raise HTTPException(
            status_code=status_code,
            detail=error
        )

    return result


@router.get("/sessions/{session_id}/report")
def get_interview_report(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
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

@router.get("/sessions/{session_id}/next-question")
def get_next_question(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):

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