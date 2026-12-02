from app.config import database as database_module


def get_recruiter_dashboard(recruiter_id):

    database = database_module.database

    jobs = database["job_posts"]

    applications = database["job_applications"]

    total_jobs = jobs.count_documents({

        "recruiter_id": recruiter_id

    })

    open_jobs = jobs.count_documents({

        "recruiter_id": recruiter_id,

        "status": "open"

    })

    total_applications = applications.count_documents({

        "recruiter_id": recruiter_id

    })

    shortlisted = applications.count_documents({

        "recruiter_id": recruiter_id,

        "status": "shortlisted"

    })

    rejected = applications.count_documents({

        "recruiter_id": recruiter_id,

        "status": "rejected"

    })

    interview_candidates = applications.count_documents({

        "recruiter_id": recruiter_id,

        "status": "interview"

    })

    hired = applications.count_documents({

        "recruiter_id": recruiter_id,

        "status": "hired"

    })

    return {

        "total_jobs": total_jobs,

        "open_jobs": open_jobs,

        "total_applications": total_applications,

        "shortlisted_candidates": shortlisted,

        "rejected_candidates": rejected,

        "interview_candidates": interview_candidates,

        "hired_candidates": hired

    }