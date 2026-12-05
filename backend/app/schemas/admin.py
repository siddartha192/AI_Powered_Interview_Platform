
from pydantic import BaseModel
from typing import Optional


class AdminUserResponse(BaseModel):
    id: str
    full_name: Optional[str] = None
    email: str
    role: str
    is_active: bool


class UserStatusUpdate(BaseModel):
    is_active: bool
