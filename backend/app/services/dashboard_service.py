
from app.config.database import get_database


def get_candidate_dashboard(user_id: str):

    database = get_database()

    interview_collection = database["interview_sessions"]
    coding_collection = database["coding_submissions"]
    skill_collection = database["candidate_skill_profiles"]
    application_collection = database["job_applications"]
    resume_collection = database["resumes"]

    # Interview statistics
    total_interviews = interview_collection.count_documents({
        "user_id": user_id
    })

    completed_interviews = interview_collection.count_documents({
        "user_id": user_id,
        "status": "completed"
    })

    # Coding statistics
    total_coding_submissions = coding_collection.count_documents({
        "user_id": user_id
    })

    coding_result = list(
        coding_collection.aggregate([
            {"$match": {"user_id": user_id}},
            {
                "$group": {
                    "_id": None,
                    "average_score": {"$avg": "$score"}
                }
            }
        ])
    )

    average_coding_score = 0.0

    if coding_result:
        average_coding_score = round(
            coding_result[0].get("average_score") or 0,
            2
        )

    # Skill profile statistics
    skill_profile = skill_collection.find_one({
        "user_id": user_id
    })

    total_skills = 0
    overall_skill_score = None

    if skill_profile:
        total_skills = len(skill_profile.get("skills", []))
        overall_skill_score = skill_profile.get("overall_score")

    # Job application statistics
    total_applications = application_collection.count_documents({
        "candidate_id": user_id
    })

    application_status_counts = {
        "applied": 0,
        "under_review": 0,
        "shortlisted": 0,
        "rejected": 0,
        "interview_scheduled": 0,
        "hired": 0
    }

    application_results = list(
        application_collection.aggregate([
            {"$match": {"candidate_id": user_id}},
            {
                "$group": {
                    "_id": "$status",
                    "count": {"$sum": 1}
                }
            }
        ])
    )

    for item in application_results:
        status = item["_id"]

        if status in application_status_counts:
            application_status_counts[status] = item["count"]

    # Resume statistics
    total_resumes = resume_collection.count_documents({
        "user_id": user_id
    })

    return {
        "total_interviews": total_interviews,
        "completed_interviews": completed_interviews,
        "total_coding_submissions": total_coding_submissions,
        "average_coding_score": average_coding_score,
        "total_skills": total_skills,
        "overall_skill_score": overall_skill_score,
        "total_applications": total_applications,
        "application_status_counts": application_status_counts,
        "total_resumes": total_resumes
    }
