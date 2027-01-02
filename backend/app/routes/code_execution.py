
from fastapi import APIRouter, Depends, HTTPException
from app.utils.security import require_role

from app.schemas.code_execution import (
    CodeExecutionRequest,
    CodeExecutionResponse
)

from app.services.code_execution_service import (
    validate_language
)

from app.services.judge0_service import (
    execute_code
)


router = APIRouter(
    prefix="/code-execution",
    tags=["Code Execution"],
    dependencies=[Depends(require_role("candidate"))]
)


@router.post("/validate")
def validate_code(request: CodeExecutionRequest):

    try:
        language_config = validate_language(
            request.language
        )

        return {
            "valid": True,
            "language": request.language.lower(),
            "language_id": language_config["language_id"],
            "message": "Programming language is supported."
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post(
    "/run",
    response_model=CodeExecutionResponse
)
async def run_code(request: CodeExecutionRequest):

    try:
        language_config = validate_language(
            request.language
        )

        result = await execute_code(
            source_code=request.source_code,
            language_id=language_config["language_id"],
            stdin=request.stdin
        )

        status = result.get("status", {})

        return {
            "status": status.get(
                "description",
                "Unknown"
            ),

            "output": result.get("stdout") or "",

            "error": (
                result.get("stderr")
                or result.get("compile_output")
                or result.get("message")
                or ""
            ),

            "execution_time_ms": round(
                float(result.get("time") or 0) * 1000,
                2
            ),

            "memory_kb": float(
                result.get("memory") or 0
            )
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except TimeoutError as error:

        raise HTTPException(
            status_code=504,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=502,
            detail=f"Code execution service error: {str(error)}"
        )
