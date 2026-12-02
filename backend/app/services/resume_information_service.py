import re

KNOWN_SKILLS = [
    "Java",
    "Python",
    "C",
    "C++",
    "JavaScript",
    "React",
    "Node.js",
    "Spring Boot",
    "FastAPI",
    "SQL",
    "MongoDB",
    "MySQL",
    "PostgreSQL",
    "HTML",
    "CSS",
    "Machine Learning",
    "Deep Learning",
    "Data Structures",
    "Algorithms",
    "Git"
]


def extract_email(text: str):

    pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"

    match = re.search(pattern, text)

    return match.group(0) if match else None


def extract_phone(text: str):

    pattern = r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)"

    match = re.search(pattern, text)

    return match.group(0) if match else None


def extract_skills(text: str):

    found_skills = []

    text_lower = text.lower()

    for skill in KNOWN_SKILLS:

        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(skill.lower())
            + r"(?![a-z0-9])"
        )

        if re.search(pattern, text_lower):
            found_skills.append(skill)

    return found_skills


def extract_resume_information(text: str):

    return {
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text)
    }
