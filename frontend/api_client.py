import os

import requests


API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


def check_backend() -> bool:

    try:

        response = requests.get(
            f"{API_URL}/health",
            timeout=3
        )

        return response.status_code == 200

    except requests.RequestException:

        return False


def review_document(
    filename: str,
    content: bytes,
    content_type: str
) -> dict:

    files = {
        "file": (
            filename,
            content,
            content_type
        )
    }

    response = requests.post(
        f"{API_URL}/review",
        files=files,
        timeout=120
    )

    response.raise_for_status()

    return response.json()