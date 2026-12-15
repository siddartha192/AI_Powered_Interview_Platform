
from pydantic import BaseModel, Field

class CodeExecutionRequest(BaseModel):
    question_id: str

    language: str = Field(
        ...,
        min_length=1,
        max_length=20
    )

    source_code: str = Field(
        ...,
        min_length=1,
        max_length=50000
    )

    stdin: str = Field(
        default="",
        max_length=10000
    )

class CodeExecutionResponse(BaseModel):
    status: str
    output: str = ""
    error: str = ""
    execution_time_ms: float = 0
    memory_kb: float = 0