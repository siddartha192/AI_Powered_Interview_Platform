import json
import logging
import os

import httpx
from dotenv import load_dotenv
from google import genai
from google.genai import types

import app.config.database as database_module

load_dotenv(dotenv_path=database_module.ENV_FILE)

logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
GEMINI_FALLBACK_MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

_last_provider = "none"


def get_last_ai_provider() -> str:
    """Return the AI provider used by the most recent generate_ai_json call."""
    return _last_provider


def _extract_json_text(raw_text: str) -> str:
    """Strip optional markdown code fences before parsing JSON."""
    text = (raw_text or "").strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


def _generate_with_gemini(prompt: str):
    if not GEMINI_API_KEY:
        return None

    client = genai.Client(api_key=GEMINI_API_KEY)
    models_to_try = list(dict.fromkeys([GEMINI_MODEL, *GEMINI_FALLBACK_MODELS]))

    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=(
                        "You are an expert technical interviewer. "
                        "Follow the requested output format exactly. "
                        "Return valid JSON only."
                    ),
                    response_mime_type="application/json",
                    temperature=0.3,
                ),
            )
            raw_text = _extract_json_text(response.text or "")
            if not raw_text:
                continue
            return json.loads(raw_text)
        except Exception as exc:
            logger.warning("Gemini JSON generation failed for %s: %s", model_name, exc)

    return None


def _generate_with_ollama(prompt: str):
    url = f"{OLLAMA_BASE_URL}/api/chat"
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an expert technical interviewer. "
                    "Follow the requested output format exactly. "
                    "Return valid JSON only."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        "format": "json",
        "stream": False,
        "options": {"temperature": 0.3},
    }

    try:
        response = httpx.post(url, json=payload, timeout=15.0)
        response.raise_for_status()
        result = response.json()
        content = _extract_json_text(result["message"]["content"])
        return json.loads(content)
    except (httpx.HTTPError, KeyError, ValueError, TypeError):
        return None


def generate_ai_json(prompt: str):
    """Generate structured JSON using Gemini first, then Ollama fallback."""
    global _last_provider

    gemini_result = _generate_with_gemini(prompt)
    if gemini_result is not None:
        _last_provider = "gemini_ai"
        return gemini_result

    ollama_result = _generate_with_ollama(prompt)
    if ollama_result is not None:
        _last_provider = "ollama_ai"
        return ollama_result

    _last_provider = "none"
    return None
