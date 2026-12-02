from pydantic import BaseModel
from typing import List, Optional


class SkillDetail(BaseModel):

    skill_name: str

    score: Optional[float] = None

    level: str

    interview_count: int = 0

    resume_evidence: bool = False


class SkillProfileResponse(BaseModel):

    user_id: str

    skills: List[SkillDetail]

    overall_score: Optional[float] = None

    strengths: List[str]

    improvement_areas: List[str]