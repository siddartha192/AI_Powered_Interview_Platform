from pydantic import BaseModel


class ApplicationCreateRequest(BaseModel):

    job_id: str

    resume_id: str | None = None


class ApplicationStatusRequest(BaseModel):

    status: str