
from datetime import datetime, timezone

from app.config.database import get_database

from app.services.parsed_resume_service import (
    get_parsed_resume
)

from app.utils.nlp_utils import (
    extract_sections,
    tokenize_text
)


def evaluate_resume(user_id: str, resume_id: str):

    parsed_resume = get_parsed_resume(
        resume_id,
        user_id
    )

    resume_text = parsed_resume["extracted_text"]

    sections = extract_sections(resume_text)

    information = parsed_resume.get(
        "information",
        {}
    )

    skills = information.get(
        "skills",
        []
    )

    email = information.get("email")

    phone = information.get("phone")

    # Evaluate resume sections
    section_checks = {
        "education": bool(sections.get("education")),
        "experience": bool(sections.get("experience")),
        "skills": bool(skills) or bool(sections.get("skills")),
        "projects": bool(sections.get("projects")),
        "certifications": bool(sections.get("certifications"))
    }

    # Evaluate contact information
    contact_checks = {
        "email": bool(email),
        "phone": bool(phone)
    }

    completed_sections = sum(
        section_checks.values()
    )

    total_sections = len(section_checks)

    section_score = round(
        completed_sections / total_sections * 100,
        2
    )

    completed_contacts = sum(
        contact_checks.values()
    )

    contact_score = round(
        completed_contacts / len(contact_checks) * 100,
        2
    )

    tokens = tokenize_text(resume_text)

    word_count = len(tokens)

    # Initial completeness score
    overall_score = round(
        (section_score * 0.70) +
        (contact_score * 0.30),
        2
    )

    strengths = []

    improvements = []

    if skills:
        strengths.append(
            "Technical skills were identified."
        )
    else:
        improvements.append(
            "Add a clearly labeled skills section."
        )

    if email:
        strengths.append(
            "Email address is available."
        )
    else:
        improvements.append(
            "Add a valid email address."
        )

    if phone:
        strengths.append(
            "Phone number is available."
        )
    else:
        improvements.append(
            "Add a contact phone number."
        )

    if sections.get("education"):
        strengths.append(
            "Education information was identified."
        )
    else:
        improvements.append(
            "Add your educational qualifications."
        )

    if sections.get("projects"):
        strengths.append(
            "Project information was identified."
        )
    else:
        improvements.append(
            "Add relevant academic or personal projects."
        )

    if sections.get("experience"):
        strengths.append(
            "Experience information was identified."
        )
    else:
        improvements.append(
            "Add internships or work experience if available."
        )

    if word_count < 100:
        improvements.append(
            "Resume content appears short. "
            "Add relevant details where appropriate."
        )

    result = {
        "user_id": user_id,
        "resume_id": resume_id,
        "overall_score": overall_score,
        "section_score": section_score,
        "contact_score": contact_score,
        "word_count": word_count,
        "detected_skills": skills,
        "detected_sections": section_checks,
        "contact_information": {
            "email": email,
            "phone": phone
        },
        "strengths": strengths,
        "improvements": improvements,
        "created_at": datetime.now(timezone.utc)
    }

    db = get_database()

    collection = db["resume_evaluations"]

    insert_result = collection.insert_one(result)

    result["_id"] = str(insert_result.inserted_id)

    return result   
