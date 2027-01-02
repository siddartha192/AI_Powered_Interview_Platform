from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Literal, Optional

class UserRegister(BaseModel):
    name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=72
    )

    role: Literal["candidate", "recruiter"] = "candidate"


class UserLogin(BaseModel):
    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=72
    )


class UserResponse(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True
    )

    id : str = Field(alias="_id")
    name: str
    email: EmailStr
    role: str

class LoginResponse(BaseModel):
    message: str
    access_token : str
    token_type : str = "bearer"
    user: UserResponse
    