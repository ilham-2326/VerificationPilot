#tests the API from pathlib import Path
from pathlib import Path 
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.api.main import app


client = TestClient(app)


# Test 1 - Home endpoint
def test_home():

    response = client.get("/")

    assert response.status_code == 200

    assert "message" in response.json()


# Test 2 - Health endpoint
def test_health():

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy"
    }


# Test 3 - Missing file
def test_missing_file():

    response = client.post("/review")

    assert response.status_code == 422


# Test 4 - Unsupported file type
def test_invalid_file_type():

    response = client.post(
        "/review",
        files={
            "file": (
                "document.txt",
                b"hello",
                "text/plain"
            )
        }
    )

    assert response.status_code == 415


# Test 5 - Empty image
def test_empty_file():

    response = client.post(
        "/review",
        files={
            "file": (
                "empty.png",
                b"",
                "image/png"
            )
        }
    )

    assert response.status_code == 400


# Test 6 - Corrupted image
def test_corrupted_image():

    response = client.post(
        "/review",
        files={
            "file": (
                "fake.png",
                b"not a real image",
                "image/png"
            )
        }
    )

    assert response.status_code == 400


# Test 7 - Oversized image
def test_large_file():

    large_file = b"x" * (5 * 1024 * 1024 + 1)

    response = client.post(
        "/review",
        files={
            "file": (
                "large.png",
                large_file,
                "image/png"
            )
        }
    )

    assert response.status_code == 413


# Test 8 - Successful document review
@patch("app.api.main.run_agent")
def test_successful_review(mock_agent):

    mock_agent.return_value = {
        "filename": "blurry.png",
        "quality": {"passed": False},
        "validation": {},
        "issues": ["blurry"],
        "guidelines": [],
        "next_step": "request_new_photo",
        "retrieval_status": "success",
        "explanation": "Please retake the image.",
        "citations": [],
        "source": "fallback",
        "tools_used": ["image_quality"],
        "processing_time_seconds": 0.5
    }

    image = Path(
        "data/synthetic/blurry.png"
    ).read_bytes()

    response = client.post(
        "/review",
        files={
            "file": (
                "blurry.png",
                image,
                "image/png"
            )
        }
    )

    assert response.status_code == 200

    assert response.json()["next_step"] == "request_new_photo"

    mock_agent.assert_called_once()


# Test 9 - Unexpected agent failure
@patch("app.api.main.run_agent")
def test_agent_failure(mock_agent):

    mock_agent.side_effect = RuntimeError(
        "Agent failed"
    )

    image = Path(
        "data/synthetic/normal.png"
    ).read_bytes()

    response = client.post(
        "/review",
        files={
            "file": (
                "normal.png",
                image,
                "image/png"
            )
        }
    )

    assert response.status_code == 500

    assert response.json()["detail"] == (
        "Document analysis failed."
    )