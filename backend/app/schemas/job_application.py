
from pydantic import BaseModel, Field
from typing import Literal, Optional


class JobApplicationCreate(BaseModel):

    job_id: str = Field(
        min_length=24,
        max_length=24
    )

    resume_id: str = Field(
        min_length=24,
        max_length=24
    )

    cover_letter: Optional[str] = Field(
        default=None,
        max_length=5000
    )


class JobApplicationStatusUpdate(BaseModel):

    status: Literal[
        "applied",
        "under_review",
        "shortlisted",
        "rejected",
        "interview_scheduled",
        "hired"
    ]

    recruiter_notes: Optional[str] = Field(
        default=None,
        max_length=5000
    )
