from pydantic import BaseModel, Field
from typing import Optional


class CodeExecutionRequest(BaseModel):
    question_id: str
    language: str
    source_code: str = Field(min_length=1)


class CodeExecutionResponse(BaseModel):
    status: str
    output: Optional[str] = None
    error: Optional[str] = None
    execution_time_ms: Optional[float] = None
    memory_kb: Optional[float] = None