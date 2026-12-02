import app.config.database as database_module


def get_candidate_dashboard(user_id):
    database = database_module.database

    interview_collection = database["interview_sessions"]
    coding_collection = database["coding_submissions"]
    skill_collection = database["candidate_skill_profiles"]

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
            coding_result[0]["average_score"] or 0,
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

    return {
        "total_interviews": total_interviews,
        "completed_interviews": completed_interviews,
        "total_coding_submissions": total_coding_submissions,
        "average_coding_score": average_coding_score,
        "total_skills": total_skills,
        "overall_skill_score": overall_skill_score
    }