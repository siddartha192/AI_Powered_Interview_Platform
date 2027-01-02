
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import logging

from fastapi import Request
from fastapi.responses import JSONResponse

from pymongo.errors import ConnectionFailure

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
    recruiter_verification,
    admin_recruiter,
    company_roadmap,
    roadmap_research,
    roadmap_generation,
    job_recommendation,
    performance_report,
    preparation_plan
)

from app.routes.health import router as health_router
from app.routes.auth import router as auth_router
from app.routes.profile import router as profile_router


# MongoDB connection lifecycle
@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        connect_to_mongodb()
        yield
    finally:
        close_mongodb_connection()


# FastAPI application
app = FastAPI(
    title="AI Interview Platform API",
    description="Backend API for AI-powered interview preparation",
    version="1.0.0",
    lifespan=lifespan
)

database_logger = logging.getLogger("careerpilot.database")


@app.exception_handler(ConnectionFailure)
async def database_connection_exception_handler(
    request: Request,
    exc: ConnectionFailure
):
    database_logger.warning(
        "Database unavailable: %s %s (%s)",
        request.method,
        request.url.path,
        type(exc).__name__
    )

    return JSONResponse(
        status_code=503,
        content={
            "detail": (
                "Database service is temporarily unavailable. "
                "Please try again shortly."
            ),
            "error_code": "DATABASE_UNAVAILABLE"
        },
        headers={
            "Retry-After": "10"
        }
    )

# Frontend CORS configuration
frontend_origins = os.getenv(
    "FRONTEND_ORIGINS",
    "http://localhost:5173"
)

allowed_origins = [
    origin.strip()
    for origin in frontend_origins.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Register routers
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

app.include_router(job.router)
app.include_router(job_application.router)

app.include_router(coding_question.router)
app.include_router(code_execution.router)
app.include_router(coding_evaluation.router)
app.include_router(coding_submission.router)

app.include_router(dashboard.router)

app.include_router(recruiter.router)
app.include_router(recruiter_candidates.router)
app.include_router(recruiter_dashboard.router)

app.include_router(notification.router)

app.include_router(admin.router)
app.include_router(recruiter_verification.router)

app.include_router(admin_recruiter.router)

app.include_router(roadmap_generation.router)
app.include_router(company_roadmap.router)
app.include_router(roadmap_research.router)

app.include_router(job_recommendation.router)

app.include_router(performance_report.router)

app.include_router(preparation_plan.router)


# Root endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to the AI Interview Platform API",
        "status": "running"
    }


# Available modules endpoint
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
