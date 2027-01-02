"""Use existing candidate evidence when the candidate opts in."""
import re
from math import isfinite

from app.config.database import get_database
from app.services.job_analysis_service import normalize_skill
from app.services.skill_profile_service import build_candidate_skill_profile


def build_interview_context(user_id, job_title, skills, interview_type, difficulty):
    requested_difficulty = difficulty
    priorities = []
    assessed = []
    selected = {}

    for skill in skills or []:
        if isinstance(skill, str) and skill.strip():
            key = normalize_skill(skill)
            if key:
                selected.setdefault(key, skill.strip())

    # Technical assessments should not determine the level of an HR interview.
    if selected and interview_type in ("technical", "mixed"):
        profile = build_candidate_skill_profile(str(user_id))
        by_key = {
            normalize_skill(item["skill_name"]): item
            for item in profile.get("skills", [])
        }

        def priority(status, score):
            return {
                "missing": 0,
                "needs_improvement": 1,
                "unverified": 2,
                "developing": 3,
                "strong": 4,
            }[status], score if score is not None else 0

        ranked = []
        for key, label in selected.items():
            entry = by_key.get(key)
            score = (entry or {}).get("score")
            valid = (
                isinstance(score, (int, float))
                and not isinstance(score, bool)
                and isfinite(score)
                and 0 <= score <= 100
            )
            if not entry:
                status = "missing"
            elif not valid:
                status = "unverified"
            else:
                assessed.append(float(score))
                status = (
                    "needs_improvement" if score < 65
                    else "developing" if score < 80
                    else "strong"
                )
            ranked.append((priority(status, score if valid else None), label, status))

        for _, label, status in sorted(ranked, key=lambda item: item[0]):
            if status != "strong":
                priorities.append(label)

        # No assessed evidence? Retain the candidate's selected difficulty.
        # Hard is only selected when every selected skill is strongly assessed.
        if assessed:
            if min(assessed) < 65:
                difficulty = "easy"
            elif len(assessed) == len(selected) and min(assessed) >= 80:
                difficulty = "hard"
            else:
                difficulty = "medium"

    # Only completed interviews for this candidate, role and interview type.
    cursor = get_database()["interview_sessions"].find(
        {
            "user_id": str(user_id),
            "status": "completed",
            "job_title": {
                "$regex": "^" + re.escape(job_title.strip()) + "$",
                "$options": "i",
            },
            "interview_type": interview_type,
        },
        {"questions.question": 1, "_id": 0},
    ).sort("created_at", -1).limit(5)

    recent_questions = []
    seen = set()
    for session in cursor:
        for question in session.get("questions", []):
            value = question.get("question")
            if isinstance(value, str) and value.strip():
                # Bound external AI context and avoid sending answer text.
                value = value.strip()
                if len(value) > 1000:
                    continue
                key = " ".join(value.casefold().split())
                if key not in seen:
                    seen.add(key)
                    recent_questions.append(value)
                if len(recent_questions) >= 20:
                    break
        if len(recent_questions) >= 20:
            break

    return {
        "enabled": True,
        "requested_difficulty": requested_difficulty,
        "difficulty": difficulty,
        "priority_skills": priorities[:10],
        "recent_questions": recent_questions,
        "historical_questions_considered": len(recent_questions),
        "assessed_skill_count": len(assessed),
    }
