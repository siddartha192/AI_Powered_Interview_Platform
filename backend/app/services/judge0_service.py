import os
import asyncio
import httpx

from dotenv import load_dotenv

load_dotenv()

JUDGE0_BASE_URL = os.getenv(
    "JUDGE0_BASE_URL",
    "https://ce.judge0.com"
).rstrip("/")

JUDGE0_API_KEY = os.getenv("JUDGE0_API_KEY")
JUDGE0_RAPIDAPI_HOST = os.getenv("JUDGE0_RAPIDAPI_HOST")


def get_judge0_headers():
    headers = {
        "Content-Type": "application/json"
    }

    if JUDGE0_API_KEY and JUDGE0_RAPIDAPI_HOST:
        headers["X-RapidAPI-Key"] = JUDGE0_API_KEY
        headers["X-RapidAPI-Host"] = JUDGE0_RAPIDAPI_HOST

    return headers


async def execute_code(
    source_code,
    language_id,
    stdin=""
):
    headers = get_judge0_headers()

    payload = {
        "source_code": source_code,
        "language_id": language_id,
        "stdin": stdin,
        "cpu_time_limit": 2,
        "wall_time_limit": 5,
        "memory_limit": 128000
    }

    async with httpx.AsyncClient(timeout=30.0) as client:

        # Step 1: Submit code
        response = await client.post(
            f"{JUDGE0_BASE_URL}/submissions/",
            params={
                "base64_encoded": "false",
                "wait": "false"
            },
            headers=headers,
            json=payload
        )

        response.raise_for_status()

        token = response.json().get("token")

        if not token:
            raise RuntimeError(
                "Judge0 did not return a submission token"
            )

        # Step 2: Poll for result
        for attempt in range(20):

            await asyncio.sleep(1)

            result_response = await client.get(
                f"{JUDGE0_BASE_URL}/submissions/{token}",
                params={
                    "base64_encoded": "false",
                    "fields": (
                        "stdout,stderr,time,memory,"
                        "compile_output,message,status"
                    )
                },
                headers=headers
            )

            result_response.raise_for_status()

            result = result_response.json()

            status = result.get("status", {})
            status_id = status.get("id")

            # 1 = In Queue, 2 = Processing
            if status_id not in [1, 2]:
                return result

        raise TimeoutError(
            "Code execution timed out while waiting for Judge0"
        )