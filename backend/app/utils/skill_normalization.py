"""Shared skill aliases; independent of database access."""

SKILL_ALIASES = {
    "js": "javascript",
    "reactjs": "react",
    "nodejs": "node.js",
    "mongodb": "mongodb",
    "mongo": "mongodb",
    "postgres": "postgresql",
    "spring": "spring boot",
    "restful api": "rest api"
}


def normalize_skill(skill: str):

    skill = skill.strip().lower()

    return SKILL_ALIASES.get(
        skill,
        skill
    )
