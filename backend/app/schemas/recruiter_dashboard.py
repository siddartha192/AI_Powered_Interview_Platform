from pydantic import BaseModel
from typing import Dict, List, Any


class RecruiterDashboardResponse(BaseModel):
    total_jobs: int
    open_jobs: int
    closed_jobs: int
    total_applications: int
    application_status_counts: Dict[str, int]
    recent_applications: List[Dict[str, Any]]