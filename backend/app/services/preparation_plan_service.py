"""Schedule practice from the existing skill-gap algorithm (no LLM required)."""
from app.services.skill_profile_service import analyze_skill_gap_for_target

PRIORITY = {
    "missing": 0,
    "needs_improvement": 1,
    "unverified": 2,
    "developing": 3,
    "strong": 4,
}

WEIGHT = {
    "missing": 3,
    "needs_improvement": 3,
    "unverified": 2,
    "developing": 2,
    "strong": 1,
}


def _daily_tasks(skill, status, minutes, visit):
    study = minutes * 40 // 100
    practice = minutes * 40 // 100
    assessment = minutes - study - practice

    instructions = {
        "missing": (
            f"Study the fundamentals of {skill}; write down key concepts.",
            f"Complete a beginner exercise or small hands-on example of {skill}.",
        ),
        "needs_improvement": (
            f"Review errors from earlier {skill} assessments and revise weak concepts.",
            f"Redo a related exercise without looking at the previous solution.",
        ),
        "unverified": (
            f"Review key concepts and explain {skill} in your own words.",
            f"Demonstrate {skill} with an example or small task.",
        ),
        "developing": (
            f"Review intermediate concepts and common mistakes in {skill}.",
            f"Solve a new role-relevant exercise involving {skill}.",
        ),
        "strong": (
            f"Revise advanced or edge-case concepts in {skill}.",
            f"Complete a timed or more challenging {skill} exercise.",
        ),
    }
    study_instruction, practice_instruction = instructions[status]
    if visit > 1:
        study_instruction = f"Review your previous notes on {skill}, then study a new subtopic."
        practice_instruction = f"Try a different {skill} exercise and correct earlier mistakes."

    return [
        {"title": "Study and revise", "minutes": study, "instruction": study_instruction},
        {"title": "Hands-on practice", "minutes": practice, "instruction": practice_instruction},
        {
            "title": "Self-check",
            "minutes": assessment,
            "instruction": (
                f"Explain {skill} from memory or answer one practice question. "
                "Record one error or improvement goal."
            ),
        },
    ]


def build_preparation_plan(user_id, request):
    # Existing service rebuilds the profile from platform records and normalizes skills.
    gap = analyze_skill_gap_for_target(
        user_id=str(user_id),
        target_role=request.target_role,
        required_skills=request.required_skills,
    )
    rows = gap["skill_breakdown"]
    if not rows:
        raise ValueError("No valid target skills remain after normalization.")

    ranked = sorted(
        rows,
        key=lambda row: (
            PRIORITY[row["status"]],
            row["score"] if row["score"] is not None else 0,
            row["skill"].casefold(),
        ),
    )

    # First give each skill a day, in priority order, as far as the duration allows.
    # Remaining days repeat higher-priority skills more often.
    queue = list(ranked[:request.days])
    weighted_cycle = [
        row
        for round_number in range(max(WEIGHT.values()))
        for row in ranked
        if WEIGHT[row["status"]] > round_number
    ]
    while len(queue) < request.days:
        queue.append(weighted_cycle[(len(queue) - len(ranked)) % len(weighted_cycle)])

    visits = {}
    schedule = []
    for day, row in enumerate(queue, start=1):
        skill = row["skill"]
        visits[skill] = visits.get(skill, 0) + 1
        schedule.append({
            "day": day,
            "skill": skill,
            "status": row["status"],
            "score": row["score"],
            "tasks": _daily_tasks(skill, row["status"], request.minutes_per_day, visits[skill]),
            "evidence_goal": (
                "Finish one practice exercise or explanation, identify one improvement, "
                "and complete a focused platform assessment when time permits."
            ),
        })

    covered = set(visits)
    return {
        "target_role": gap["target_role"],
        "days": request.days,
        "minutes_per_day": request.minutes_per_day,
        "total_minutes": request.days * request.minutes_per_day,
        "readiness_score": gap["readiness_score"],
        "skill_coverage_percentage": gap["skill_coverage_percentage"],
        "assessment_coverage_percentage": gap["assessment_coverage_percentage"],
        "priority_skills": [row["skill"] for row in ranked if row["status"] != "strong"],
        "unscheduled_skills": [row["skill"] for row in ranked if row["skill"] not in covered],
        "required_skills": [row["skill"] for row in ranked],
        "schedule": schedule,
        "generation_method": "skill_evidence_rules",
    }
