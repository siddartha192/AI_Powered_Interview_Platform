from pydantic import BaseModel, Field, HttpUrl
from typing import Optional


class RecruiterProfileUpdate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    company_name: str = Field(min_length=2, max_length=150)
    designation: str = Field(min_length=2, max_length=100)

    company_website: Optional[HttpUrl] = None
    company_description: Optional[str] = None
    location: Optional[str] = None
    contact_email: Optional[str] = None


class RecruiterProfileResponse(BaseModel):
    id: str
    user_id: str
    full_name: str
    company_name: str
    designation: str
    company_website: Optional[str] = None
    company_description: Optional[str] = None
    location: Optional[str] = None
    contact_email: Optional[str] = None
    verification_status: str
    admin_notes: Optional[str] = None