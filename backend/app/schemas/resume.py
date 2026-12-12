from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


class ResumeResponse(BaseModel):

    id: str = Field(alias="_id")

    user_id: str
    filename: str
    original_filename: str
    file_type: str
    file_size: int
    uploaded_at: datetime

    model_config = ConfigDict(
        populate_by_name=True
    )