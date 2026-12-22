
import os
import asyncio
import ipaddress

from datetime import datetime, timezone
from urllib.parse import urlparse

import httpx

from bs4 import BeautifulSoup
from dotenv import load_dotenv

import app.config.database as database_module


load_dotenv(dotenv_path=database_module.ENV_FILE)

TAVILY_API_URL = "https://api.tavily.com/search"

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

MAX_RESULTS = 5
MAX_TEXT_LENGTH = 6000
MAX_HTML_SIZE = 2_000_000


def build_search_query(
    company_name: str,
    role_title: str,
    experience_level: str,
    skills: list[str]
) -> str:

    query = (
        f"{company_name} {role_title} hiring process "
        f"interview questions technical skills "
        f"{experience_level}"
    )

    if skills:
        query += " " + " ".join(skills)

    query += (
        " official careers recruitment process "
        "technical interview preparation"
    )

    return query


def is_safe_public_url(url: str) -> bool:
    """
    Basic protection against fetching local/private addresses.
    Only public HTTP and HTTPS URLs are accepted.
    """

    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return False

        hostname = parsed.hostname

        if not hostname:
            return False

        if hostname.lower() in {
            "localhost",
            "metadata.google.internal"
        }:
            return False

        if hostname.endswith(".local"):
            return False

        try:
            ip = ipaddress.ip_address(hostname)

            if not ip.is_global:
                return False

        except ValueError:
            # The hostname is a domain name, not an IP address.
            pass

        return True

    except Exception:
        return False


def extract_html_text(html: str) -> str:
    """
    Extract readable text from an HTML webpage.
    """

    soup = BeautifulSoup(html, "html.parser")

    # Remove elements that normally do not contain
    # useful article or career information.

    for element in soup([
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "noscript",
        "svg",
        "iframe"
    ]):
        element.decompose()

    text = soup.get_text(
        separator=" ",
        strip=True
    )

    return text[:MAX_TEXT_LENGTH]


async def scrape_webpage(
    client: httpx.AsyncClient,
    url: str
) -> str:
    """
    Retrieve and extract text from a public webpage.

    Redirects are not followed automatically so that
    an unvalidated redirect cannot send the request
    to an internal address.
    """

    if not is_safe_public_url(url):
        return ""

    try:
        response = await client.get(url)

        if response.status_code != 200:
            return ""

        content_type = response.headers.get(
            "content-type",
            ""
        ).lower()

        if "text/html" not in content_type:
            return ""

        if len(response.content) > MAX_HTML_SIZE:
            return ""

        return extract_html_text(response.text)

    except httpx.HTTPError:
        return ""

    except Exception:
        return ""


async def search_web(
    company_name: str,
    role_title: str,
    experience_level: str,
    skills: list[str]
) -> dict:

    if not TAVILY_API_KEY:
        raise ValueError(
            "TAVILY_API_KEY is missing from backend .env"
        )

    search_query = build_search_query(
        company_name,
        role_title,
        experience_level,
        skills
    )

    headers = {
        "Authorization": f"Bearer {TAVILY_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "query": search_query,
        "search_depth": "basic",
        "topic": "general",
        "max_results": MAX_RESULTS,
        "include_answer": False,
        "include_raw_content": False
    }

    async with httpx.AsyncClient(
        timeout=30.0,
        follow_redirects=False
    ) as client:

        response = await client.post(
            TAVILY_API_URL,
            headers=headers,
            json=payload
        )

        if response.status_code in (401, 403):
            raise ValueError(
                "Tavily API authentication failed. "
                "Check your TAVILY_API_KEY."
            )

        if response.status_code == 429:
            raise ValueError(
                "Tavily API rate limit or credit limit reached."
            )

        response.raise_for_status()

        data = response.json()

        search_results = data.get("results", [])

        # Retrieve webpages concurrently.
        scrape_tasks = [
            scrape_webpage(client, item.get("url", ""))
            for item in search_results[:MAX_RESULTS]
        ]

        scraped_pages = await asyncio.gather(
            *scrape_tasks
        )

    sources = []

    for index, item in enumerate(search_results[:MAX_RESULTS]):

        url = item.get("url", "")

        if not url:
            continue

        parsed_url = urlparse(url)

        # Prefer extracted webpage text.
        # Use Tavily's content snippet if scraping fails.

        extracted_text = scraped_pages[index]

        if not extracted_text:
            extracted_text = (
                item.get("content") or ""
            )[:MAX_TEXT_LENGTH]

        sources.append({
            "title": item.get("title") or "Untitled source",
            "url": url,
            "domain": parsed_url.netloc,
            "snippet": item.get("content") or "",
            "extracted_text": extracted_text,
            "published_date": item.get("published_date"),
            "relevance_score": item.get("score")
        })

    return {
        "search_query": search_query,
        "source_count": len(sources),
        "sources": sources,
        "researched_at": datetime.now(
            timezone.utc
        ).isoformat()
    }
