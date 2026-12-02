
import re


def normalize_text(text: str):

    text = text.lower()

    text = re.sub(
        r"[ \t]+",
        " ",
        text
    )

    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text
    )

    return text.strip()


def tokenize_text(text: str):

    return re.findall(
        r"[a-zA-Z][a-zA-Z0-9+#.]*",
        normalize_text(text)
    )


def extract_sections(text: str):

    section_patterns = {
        "education": r"education|academic background|qualifications",
        "experience": r"experience|work history|employment history",
        "skills": r"skills|technical skills|core competencies",
        "projects": r"projects|personal projects|academic projects",
        "certifications": r"certifications|certificates|licenses"
    }

    lines = text.splitlines()

    sections = {}

    current_section = "other"

    for line in lines:

        cleaned_line = line.strip()

        if not cleaned_line:
            continue

        matched_section = None

        for section, pattern in section_patterns.items():

            if re.fullmatch(
                r"[\s\-:]*" + pattern + r"[\s\-:]*",
                cleaned_line,
                re.IGNORECASE
            ):

                matched_section = section
                break

        if matched_section:

            current_section = matched_section

            sections.setdefault(
                current_section,
                []
            )

        else:

            sections.setdefault(
                current_section,
                []
            ).append(cleaned_line)

    return {
        section: "\n".join(content)
        for section, content in sections.items()
    }
