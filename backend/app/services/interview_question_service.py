import random
import re
from bson import ObjectId


QUESTION_BANK = [

    {
        "question": "What is inheritance in Java?",
        "skill": "Java",
        "category": "technical",
        "difficulty": "easy",
        "expected_topics": [
            "parent class",
            "child class",
            "code reusability"
        ]
    },

    {
        "question": "Explain method overloading and overriding.",
        "skill": "Java",
        "category": "technical",
        "difficulty": "medium",
        "expected_topics": [
            "same method name",
            "different parameters",
            "method overriding",
            "runtime polymorphism"
        ]
    },

    {
        "question": "What is the difference between an interface and an abstract class?",
        "skill": "Java",
        "category": "technical",
        "difficulty": "hard",
        "expected_topics": [
            "interface",
            "abstract class",
            "implementation",
            "inheritance"
        ]
    },

    {
        "question": "What is a primary key in SQL?",
        "skill": "SQL",
        "category": "technical",
        "difficulty": "easy",
        "expected_topics": [
            "unique",
            "record",
            "null"
        ]
    },

    {
        "question": "Explain the difference between INNER JOIN and LEFT JOIN.",
        "skill": "SQL",
        "category": "technical",
        "difficulty": "medium",
        "expected_topics": [
            "matching rows",
            "left table",
            "unmatched rows"
        ]
    },

    {
        "question": "What is a REST API?",
        "skill": "REST API",
        "category": "technical",
        "difficulty": "easy",
        "expected_topics": [
            "client",
            "server",
            "HTTP methods",
            "resources"
        ]
    },

    {
        "question": "Explain the role of dependency injection in Spring Boot.",
        "skill": "Spring Boot",
        "category": "technical",
        "difficulty": "hard",
        "expected_topics": [
            "dependency",
            "inversion of control",
            "container",
            "loose coupling"
        ]
    },

    {
        "question": "Tell me about yourself.",
        "skill": "Communication",
        "category": "hr",
        "difficulty": "easy",
        "expected_topics": [
            "education",
            "skills",
            "projects",
            "career goals"
        ]
    },

    {
        "question": "Describe a challenge you faced in a project.",
        "skill": "Problem Solving",
        "category": "hr",
        "difficulty": "medium",
        "expected_topics": [
            "challenge",
            "action",
            "solution",
            "result"
        ]
    },

    {
        "question": "Why should we hire you?",
        "skill": "Communication",
        "category": "hr",
        "difficulty": "medium",
        "expected_topics": [
            "skills",
            "strengths",
            "experience",
            "contribution"
        ]
    }
]


def normalize(value):
    return re.sub(r"[^a-z0-9]+", "", value.lower())


def generate_questions(
    skills,
    interview_type,
    difficulty,
    number_of_questions
):

    selected = []

    normalized_skills = {
        normalize(skill) for skill in skills
    }

    for item in QUESTION_BANK:

        skill_match = (
            normalize(item["skill"]) in normalized_skills
        )

        category_match = (
            interview_type == "mixed"
            or item["category"] == interview_type
        )

        difficulty_match = (
            item["difficulty"] == difficulty
        )

        if skill_match and category_match and difficulty_match:
            selected.append(item)

    # If not enough questions match all filters,
    # relax the difficulty filter.
    if len(selected) < number_of_questions:

        for item in QUESTION_BANK:

            skill_match = (
                normalize(item["skill"]) in normalized_skills
            )

            category_match = (
                interview_type == "mixed"
                or item["category"] == interview_type
            )

            if skill_match and category_match:
                if item not in selected:
                    selected.append(item)

    # If still not enough, use category-based questions.
    if len(selected) < number_of_questions:

        for item in QUESTION_BANK:

            category_match = (
                interview_type == "mixed"
                or item["category"] == interview_type
            )

            if category_match and item not in selected:
                selected.append(item)

    # Final fallback.
    if len(selected) < number_of_questions:

        for item in QUESTION_BANK:
            if item not in selected:
                selected.append(item)

    selected = random.sample(
        selected,
        min(number_of_questions, len(selected))
    )

    questions = []

    for item in selected:

        questions.append({
            "question_id": str(ObjectId()),
            "question": item["question"],
            "skill": item["skill"],
            "category": item["category"],
            "difficulty": item["difficulty"],
            "expected_topics": item["expected_topics"]
        })

    return questions