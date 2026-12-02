from pydantic import BaseModel, Field
from typing import Optional


class JobApplicationCreate(BaseModel):
    job_id: str
    resume_id: str
    cover_letter: Optional[str] = Field(
        default=None,
        max_length=5000
    )


class JobApplicationStatusUpdate(BaseModel):
    status: str
    recruiter_notes: Optional[str] = None