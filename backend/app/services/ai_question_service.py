from app.services.llm_service import generate_ai_json


def generate_dynamic_questions(
    job_title,
    skills,
    interview_type,
    difficulty,
    number_of_questions
):

    prompt = f"""
    Generate {number_of_questions} interview questions.

    Job role: {job_title}

    Candidate skills: {skills}

    Interview type: {interview_type}

    Difficulty: {difficulty}

    Requirements:

    1. Questions must be relevant to the job role.
    2. Cover the provided skills.
    3. Avoid duplicate questions.
    4. Use clear and professional language.
    5. Include expected topics for evaluating answers.
    6. Do not include answers to the questions.
    7. Return exactly the requested number of questions.

    Return JSON in this structure:

    {{
        "questions": [
            {{
                "question": "Question text",
                "skill": "Java",
                "category": "technical",
                "difficulty": "medium",
                "expected_topics": [
                    "topic one",
                    "topic two",
                    "topic three"
                ]
            }}
        ]
    }}
    """

    result = generate_ai_json(prompt)

    if not isinstance(result, dict):
        return None

    generated = result.get("questions")

    if not isinstance(generated, list):
        return None

    questions = []

    for item in generated:

        if not isinstance(item, dict):
            continue

        question = item.get("question")
        skill = item.get("skill")
        topics = item.get("expected_topics")

        if not isinstance(question, str) or not question.strip():
            continue

        if not isinstance(skill, str) or not skill.strip():
            continue

        if not isinstance(topics, list):
            continue

        topics = [
            topic.strip()
            for topic in topics
            if isinstance(topic, str) and topic.strip()
        ]

        if not topics:
            continue

        questions.append({
            "question": question.strip(),
            "skill": skill.strip(),
            "category": interview_type,
            "difficulty": difficulty,
            "expected_topics": topics
        })

    if len(questions) != number_of_questions:
        return None

    return questions