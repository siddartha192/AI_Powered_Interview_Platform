import httpx

from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user
from app.schemas.code_execution import CodeExecutionRequest
from app.services.code_execution_service import validate_language

router = APIRouter(
    prefix="/code-execution",
    tags=["Code Execution"]
)


@router.post("/validate")
def validate_code_execution(
    request: CodeExecutionRequest,
    current_user: dict = Depends(get_current_user)
):
    try:
        language_config = validate_language(request.language)

        return {
            "message": "Code submission is valid",
            "language": request.language.lower(),
            "extension": language_config["extension"],
            "question_id": request.question_id
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


from app.services.judge0_service import execute_code


@router.post("/run")
async def run_code(
    request: CodeExecutionRequest,
    current_user: dict = Depends(get_current_user)
):
    try:
        language_config = validate_language(request.language)

        result = await execute_code(
            source_code=request.source_code,
            language_id=language_config["language_id"],
            stdin=""
        )

        return {
            "status": result.get("status", {}).get(
                "description", "Unknown"
            ),
            "output": result.get("stdout"),
            "error": (
                result.get("stderr")
                or result.get("compile_output")
                or result.get("message")
            ),
            "execution_time_ms": (
                float(result["time"]) * 1000
                if result.get("time") is not None
                else None
            ),
            "memory_kb": result.get("memory")
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Code execution service is unavailable"
        )

    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Code execution timed out"
        )