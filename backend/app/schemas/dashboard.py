from pydantic import BaseModel
from typing import Optional


class CandidateDashboardResponse(BaseModel):
    total_interviews: int
    completed_interviews: int
    total_coding_submissions: int
    average_coding_score: float
    total_skills: int
    overall_skill_score: Optional[float] = None