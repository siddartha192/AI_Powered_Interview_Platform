
import app.config.database as database_module


def get_recruiter_dashboard(recruiter_id):

    database = database_module.get_database()

    jobs_collection = database["job_posts"]
    applications_collection = database["job_applications"]

    # Find jobs belonging to this recruiter.
    recruiter_jobs = list(
        jobs_collection.find(
            {"recruiter_id": recruiter_id},
            {"_id": 1}
        )
    )

    job_ids = [
        str(job["_id"])
        for job in recruiter_jobs
    ]

    total_jobs = len(job_ids)

    open_jobs = jobs_collection.count_documents({
        "recruiter_id": recruiter_id,
        "status": "open"
    })

    closed_jobs = jobs_collection.count_documents({
        "recruiter_id": recruiter_id,
        "status": "closed"
    })

    status_counts = {
        "applied": 0,
        "under_review": 0,
        "shortlisted": 0,
        "rejected": 0,
        "interview_scheduled": 0,
        "hired": 0
    }

    total_applications = 0
    recent_applications = []

    if job_ids:

        application_filter = {
            "job_id": {"$in": job_ids},
            "recruiter_id": recruiter_id
        }

        total_applications = applications_collection.count_documents(
            application_filter
        )

        pipeline = [
            {"$match": application_filter},
            {
                "$group": {
                    "_id": "$status",
                    "count": {"$sum": 1}
                }
            }
        ]

        status_results = list(
            applications_collection.aggregate(pipeline)
        )

        for item in status_results:
            if item["_id"] in status_counts:
                status_counts[item["_id"]] = item["count"]

        latest = applications_collection.find(
            application_filter
        ).sort("applied_at", -1).limit(5)

        for application in latest:

            recent_applications.append({
                "application_id": str(application["_id"]),
                "candidate_id": application["candidate_id"],
                "job_id": application["job_id"],
                "status": application["status"],
                "applied_at": application["applied_at"]
            })

    return {
        "total_jobs": total_jobs,
        "open_jobs": open_jobs,
        "closed_jobs": closed_jobs,
        "total_applications": total_applications,
        "application_status_counts": status_counts,
        "recent_applications": recent_applications
    }
