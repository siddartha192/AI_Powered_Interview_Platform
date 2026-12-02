
import re

from pathlib import Path
from pypdf import PdfReader
from docx import Document


def extract_text_from_pdf(file_path: str):

    reader = PdfReader(file_path)

    extracted_text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            extracted_text += page_text + "\n"

    return extracted_text


def extract_text_from_docx(file_path: str):

    document = Document(file_path)

    extracted_text = ""

    for paragraph in document.paragraphs:

        if paragraph.text.strip():
            extracted_text += paragraph.text + "\n"

    # Also extract text from tables
    for table in document.tables:

        for row in table.rows:

            row_text = []

            for cell in row.cells:
                row_text.append(cell.text.strip())

            extracted_text += " | ".join(row_text) + "\n"

    return extracted_text


def extract_resume_text(file_path: str):

    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":

        return extract_text_from_pdf(file_path)

    elif extension == ".docx":

        return extract_text_from_docx(file_path)

    else:

        raise ValueError(
            "Unsupported resume file format"
        )


def clean_resume_text(text: str):

    # Replace multiple spaces and tabs
    text = re.sub(
        r"[ \t]+",
        " ",
        text
    )

    # Remove excessive blank lines
    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text
    )

    return text.strip()


def parse_resume(file_path: str):

    raw_text = extract_resume_text(file_path)

    cleaned_text = clean_resume_text(raw_text)

    if not cleaned_text:
        raise ValueError(
            "No readable text found in the resume. "
            "The document may be scanned."
        )

    return {
        "raw_text": raw_text,
        "cleaned_text": cleaned_text
    }
