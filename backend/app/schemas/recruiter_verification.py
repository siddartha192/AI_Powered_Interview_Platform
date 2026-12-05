
from pydantic import BaseModel
from typing import Literal, Optional


class RecruiterVerificationUpdate(BaseModel):
    status: Literal["verified", "rejected"]
    admin_notes: Optional[str] = None
