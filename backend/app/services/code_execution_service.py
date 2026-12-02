SUPPORTED_LANGUAGES = {
    "python": {
        "extension": ".py",
        "language_id": 71
    },
    "java": {
        "extension": ".java",
        "language_id": 62
    },
    "c": {
        "extension": ".c",
        "language_id": 50
    },
    "cpp": {
        "extension": ".cpp",
        "language_id": 54
    }
}


def validate_language(language):
    language = language.lower().strip()

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported programming language")

    return SUPPORTED_LANGUAGES[language]