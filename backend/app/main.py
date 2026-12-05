from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.config.database import (
    connect_to_mongodb,
    close_mongodb_connection
)

from app.routes import (
    candidate_profile,
    resume,
    resume_parser,
    resume_analysis,
    resume_evaluation,
    job_analysis,
    interview,
    skill_profile,
    jobs,
    coding_submission,
    dashboard,
    code_execution,
    coding_evaluation,
    coding_question,
    recruiter,
    job,
    job_application,
    recruiter_candidates,
    recruiter_dashboard,
    notification,
    admin,
    recruiter_verification
)

from app.routes.candidate import router as candidate_router
from app.routes.health import router as health_router
from app.routes.auth import router as auth_router
from app.routes.profile import router as profile_router
from fastapi.middleware.cors import CORSMiddleware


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

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Register existing routers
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
app.include_router(coding_question.router)
app.include_router(code_execution.router)
app.include_router(coding_evaluation.router)
app.include_router(coding_submission.router)
app.include_router(dashboard.router)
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
@app.get("/modules")
def get_modules():
    return {
        "modules": [
            {"id": 1, "name": "AI Mock Interview"},
            {"id": 2, "name": "Resume Analysis"},
            {"id": 3, "name": "Coding Practice"},
            {"id": 4, "name": "Company Roadmaps"}
        ]
    }
