"""Deterministic, advisory job eligibility. No identity/demographic inputs.

All educational criteria must match the same education record. Missing or
ambiguous values stay unknown rather than being guessed from resume text.
"""
from datetime import date, datetime, timezone
from math import isfinite
import re

DEGREE_ALIASES = {
    "bacheloroftechnology": "btech", "btech": "btech",
    "bachelorofengineering": "be", "be": "be",
    "masteroftechnology": "mtech", "mtech": "mtech",
    "bachelorofscience": "bsc", "bsc": "bsc",
    "bachelorofcomputerapplications": "bca", "bca": "bca",
    "masterofcomputerapplications": "mca", "mca": "mca",
    "masterofscience": "msc", "msc": "msc",
}
BRANCH_ALIASES = {
    "computerscienceandengineering": "cse", "computerscienceengineering": "cse",
    "computerscience": "cse", "cs": "cse", "cse": "cse",
    "informationtechnology": "it", "it": "it",
    "electronicsandcommunicationengineering": "ece", "ece": "ece",
    "electricalandelectronicsengineering": "eee", "eee": "eee",
    "mechanicalengineering": "me", "me": "me",
}


def _key(value, aliases):
    if not isinstance(value, str):
        return ""
    key = re.sub(r"[^a-z0-9]", "", value.casefold().replace("&", "and"))
    return aliases.get(key, key)


def _year(value):
    if isinstance(value, str) and re.fullmatch(r"\d{4}", value.strip()):
        value = int(value)
    return value if type(value) is int and 1900 <= value <= 2100 else None


def _number(value, upper):
    if type(value) in (int, float) and isfinite(value) and 0 <= value <= upper:
        return float(value)
    return None


def _check(field, required, actual, passed):
    return {
        "field": field, "required": required, "candidate_value": actual,
        "status": "unknown" if passed is None else "met" if passed else "not_met",
    }


def _list_check(field, required, actual, aliases):
    key = _key(actual, aliases)
    allowed = {_key(x, aliases) for x in required}
    return _check(field, required, actual if key else None,
                  key in allowed if key else None)


def _education_checks(job, education):
    checks = []
    if job.get("eligible_degrees"):
        checks.append(_list_check("degree", job["eligible_degrees"],
                                  education.get("degree"), DEGREE_ALIASES))
    if job.get("eligible_branches"):
        checks.append(_list_check("branch", job["eligible_branches"],
                                  education.get("field_of_study"), BRANCH_ALIASES))
    if job.get("graduation_years"):
        year = _year(education.get("graduation_year"))
        if year is None:
            year = _year(education.get("end_year"))
        checks.append(_check("graduation_year", job["graduation_years"], year,
                             year in job["graduation_years"] if year is not None else None))
    if job.get("minimum_cgpa") is not None:
        cgpa = _number(education.get("cgpa"), 10)
        checks.append(_check("cgpa", {"minimum": job["minimum_cgpa"], "scale": 10},
                             cgpa, cgpa >= job["minimum_cgpa"] if cgpa is not None else None))
    return checks


def _rank(checks):
    # A definitive failure makes a record unsuitable even if another field is unknown.
    statuses = [x["status"] for x in checks]
    return 2 if "not_met" in statuses else 1 if "unknown" in statuses else 0


def evaluate_job_eligibility(job, profile=None):
    profile = profile or {}
    educations = [e for e in (profile.get("education") or []) if isinstance(e, dict)]
    options = [_education_checks(job, e) for e in (educations or [{}])]
    # Never combine e.g. the degree from one record and CGPA from another.
    checks = min(options, key=lambda rows: (
        _rank(rows), sum(r["status"] == "not_met" for r in rows),
        sum(r["status"] == "unknown" for r in rows)
    ))
    min_exp = job.get("experience_min") or 0
    max_exp = job.get("experience_max")
    if min_exp > 0 or max_exp is not None:
        exp = _number(profile.get("experience_years"), 60)
        passed = None if exp is None else exp >= min_exp and (max_exp is None or exp <= max_exp)
        checks.append(_check("experience_years", {"minimum": min_exp, "maximum": max_exp}, exp, passed))
    rank = _rank(checks)
    status = ("eligible", "needs_information", "not_eligible")[rank]
    summaries = {
        "eligible": "Listed eligibility criteria are met based on the profile." if checks else "No specific academic or experience criteria were listed.",
        "needs_information": "Complete missing profile information to check eligibility.",
        "not_eligible": "One or more listed criteria are not met by the current profile.",
    }
    return {"status": status, "checks": checks, "summary": summaries[status],
            "basis": "candidate_reported_profile"}


def deadline_is_open(job, today=None):
    """Inclusive UTC calendar deadline; accept legacy ISO dates and BSON datetimes."""
    deadline = job.get("application_deadline")
    if deadline is None or deadline == "":
        return True
    today = today or datetime.now(timezone.utc).date()
    if isinstance(deadline, datetime):
        deadline = deadline.astimezone(timezone.utc).date() if deadline.tzinfo else deadline.date()
    elif isinstance(deadline, str):
        try:
            deadline = date.fromisoformat(deadline)
        except ValueError:
            try:
                parsed = datetime.fromisoformat(deadline.replace("Z", "+00:00"))
                deadline = parsed.astimezone(timezone.utc).date() if parsed.tzinfo else parsed.date()
            except ValueError:
                return False
    return isinstance(deadline, date) and deadline >= today
