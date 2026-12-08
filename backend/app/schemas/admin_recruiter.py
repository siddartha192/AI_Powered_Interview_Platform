from pydantic import BaseModel, Field


class AdminRecruiterCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)


class AdminRecruiterResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str
    is_active: bool