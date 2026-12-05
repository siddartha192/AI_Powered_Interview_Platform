
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config.database import (
    connect_to_mongodb,
    close_mongodb_connection
)


from app.routes import candidate_profile
from app.routes import resume
from app.routes import resume_parser
from app.routes import resume_analysis
from app.routes import resume_evaluation
from app.routes import job_analysis
from app.routes import interview
from app.routes import skill_profile
from app.routes import jobs
from app.routes import coding_submission
from app.routes import dashboard
from app.routes import code_execution
from app.routes import coding_evaluation
from app.routes import coding_question
from app.routes import recruiter
from app.routes import job
from app.routes import job_application
from app.routes import recruiter_candidates
from app.routes import recruiter_dashboard
from app.routes import notification
from app.routes import admin
from app.routes import recruiter_verification




from app.routes.candidate import router as candidate_router
from app.routes.health import router as health_router
from app.routes.auth import router as auth_router
from app.routes.profile import router as profile_router
from app.routes import (
    coding_question,
    code_execution,
    coding_submission
)

@asynccontextmanager
async def lifespan(app: FastAPI):

    connect_to_mongodb()

    yield

    close_mongodb_connection()


app = FastAPI(
    title="AI Interview Platform API",
    description="Backend API for AI-powered interview preparation",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(candidate_router)
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(candidate_profile.router)
app.include_router(resume.router)
app.include_router(resume_parser.router)
app.include_router(resume_analysis.router)
app.include_router(resume_evaluation.router)
app.include_router(job_analysis.router)
app.include_router(interview.router)
app.include_router(skill_profile.router)
app.include_router(jobs.router)
app.include_router(coding_submission.router)
app.include_router(dashboard.router)
app.include_router(code_execution.router)
app.include_router(coding_evaluation.router)
app.include_router(coding_question.router)
app.include_router(coding_question.router)
app.include_router(code_execution.router)
app.include_router(coding_submission.router)
app.include_router(recruiter.router)
app.include_router(job.router)
app.include_router(job_application.router)
app.include_router(recruiter_candidates.router)
app.include_router(recruiter_dashboard.router)
app.include_router(notification.router)
app.include_router(admin.router)
app.include_router(recruiter_verification.router)





@app.get("/")
def home():
    return {
        "message": "Welcome to the AI Interview Platform API",
        "status": "running"
    }



@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }



@app.get("/modules")
def get_modules():
    return {
        "modules": [
            {
                "id": 1,
                "name": "AI Mock Interview"
            },
            {
                "id": 2,
                "name": "Resume Analysis"
            },
            {
                "id": 3,
                "name": "Coding Practice"
            },
            {
                "id": 4,
                "name": "Company Roadmaps"
            }
        ]
    }


