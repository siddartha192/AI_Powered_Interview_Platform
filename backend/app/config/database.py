import os

from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from pymongo import MongoClient


# Locate backend/.env reliably
BASE_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BASE_DIR / ".env"

# Load environment variables
load_dotenv(dotenv_path=ENV_FILE)

# Read MongoDB configuration FIRST
MONGODB_URI = os.getenv("MONGODB_URI")

DATABASE_NAME = os.getenv(
    "MONGODB_DATABASE",
    "ai_interview_platform"
)


# Safe diagnostic information
print("MongoDB diagnostic information")

if MONGODB_URI:
    parsed_uri = urlparse(MONGODB_URI)

    print("Username:", parsed_uri.username)
    print("Hostname:", parsed_uri.hostname)
    print("Database:", DATABASE_NAME)
    print("URI loaded: True")
else:
    print("URI loaded: False")


# Database references
client = None
database = None


def connect_to_mongodb():
    global client, database

    try:
        if not MONGODB_URI:
            raise ValueError(
                "MONGODB_URI is missing from .env"
            )

        # Create MongoDB client
        client = MongoClient(
            MONGODB_URI,
            serverSelectionTimeoutMS=5000
        )

        # Verify MongoDB connection
        client.admin.command("ping")

        # Select database
        database = client[DATABASE_NAME]
        create_database_indexes()

        print("MongoDB connected successfully!")
        print(f"Database: {DATABASE_NAME}")

    except Exception as error:
        if client is not None:
            client.close()

        client = None
        database = None

        print(f"MongoDB connection failed: {error}")
        raise


def get_database():

    if database is None:
        raise RuntimeError(
            "MongoDB is not connected"
        )

    return database


def close_mongodb_connection():
    global client, database

    if client is not None:
        client.close()
        client = None
        database = None

        print("MongoDB connection closed")

def create_database_indexes():
    db = get_database()
    db["candidates"].create_index(
        "email",
        unique=True
    )

    db["users"].create_index(
        "email",
        unique = True
    )

    db["candidates"].create_index(
        "user_id",
        unique = True
    )

    db["parsed_resumes"].create_index(
        "resume_id",
        unique=True
    )

    db["resume_analyses"].create_index(
        [
            ("user_id", 1),
            ("created_at", -1)
        ]
    )

    db["interview_sessions"].create_index(
        [("user_id", 1), ("created_at", -1)]
    )

    database["interview_answers"].create_index(
        [
            ("session_id", 1),
            ("question_id", 1)
        ],
        unique=True 
    )

    database["candidate_skill_profiles"].create_index(
        "user_id",
        unique=True
    )

    database["job_posts"].create_index(
        [("status", 1), ("created_at", -1)]
    )

    database["job_posts"].create_index(
        [("recruiter_id", 1), ("created_at", -1)]
    )

    database["job_applications"].create_index(
        [
            ("recruiter_id", 1),
            ("applied_at", -1)
        ]
    )

    database["job_applications"].create_index(
        [
            ("candidate_id", 1),
            ("applied_at", -1)
        ]
    )


    database["coding_submissions"].create_index(
        [("user_id", 1), ("submitted_at", -1)]
    )

    database["interview_sessions"].create_index(
        [("user_id", 1), ("status", 1)]
    )

    database["coding_questions"].create_index(
        [("difficulty", 1), ("created_at", -1)]
    )

    database["recruiter_profiles"].create_index(
        [("user_id", 1)],
        unique=True
    )

    database["jobs_posts"].create_index(
        [("status", 1), ("created_at", -1)]
    )

    database["jobs_posts"].create_index(
        [("recruiter_id", 1), ("created_at", -1)]
    )


    database["job_applications"].create_index(
        [
            ("candidate_id", 1),
            ("job_id", 1)
        ],
        unique=True
    )

    database["job_applications"].create_index(
        [("job_id", 1), ("applied_at", -1)]
    )


    # Resume evaluation
    db["resume_evaluations"].create_index(
        [("user_id", 1), ("created_at", -1)]
    )

    # Parsed resumes
    db["parsed_resumes"].create_index(
        [("user_id", 1), ("parsed_at", -1)]
    )

    # Job skill analysis
    db["job_skill_analyses"].create_index(
        [("user_id", 1), ("created_at", -1)]
    )

    database["notifications"].create_index(
        [("user_id", 1), ("created_at", -1)]
    )

    database["notifications"].create_index(
        [("user_id", 1), ("is_read", 1)]
    )


    # Company roadmap indexes
    db["company_roadmaps"].create_index(
        [("company_name", 1), ("role_title", 1)]
    )

    db["company_roadmaps"].create_index(
        [("is_active", 1), ("created_at", -1)]
    )

    # Candidate roadmap progress indexes
    db["candidate_roadmap_progress"].create_index(
        [
            ("user_id", 1),
            ("roadmap_id", 1),
            ("topic_id", 1)
        ],
        unique=True
    )

    db["candidate_roadmap_progress"].create_index(
        [("user_id", 1), ("roadmap_id", 1)]
    )
    print("Database indexes created successfully!")