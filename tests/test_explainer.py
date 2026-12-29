from unittest.mock import patch

from app.llm.explainer import generate_explanation
from app.llm.prompts import build_user_prompt


def sample_review():

    return {
        "issues": ["blurry"],
        "next_step": "request_new_photo",
        "retrieval_status": "success",
        "guidelines": [
            {
                "guideline_id": "Q-01",
                "guideline": "The image must be clear.",
                "recommendation": "Retake the photo."
            }
        ]
    }


def test_prompt_contains_issue():

    prompt = build_user_prompt(sample_review())

    assert "blurry" in prompt


def test_prompt_contains_decision():

    prompt = build_user_prompt(sample_review())

    assert "request_new_photo" in prompt


@patch("app.llm.explainer.generate_text")
def test_successful_generation(mock_llm):

    mock_llm.return_value = "Please retake the photo."

    result = generate_explanation(sample_review())

    assert result["source"] == "llm"
    assert result["citations"] == ["Q-01"]


@patch("app.llm.explainer.generate_text")
def test_llm_failure(mock_llm):

    mock_llm.side_effect = ValueError("API failure")

    result = generate_explanation(sample_review())

    assert result["source"] == "fallback"


def test_missing_guideline():

    review = sample_review()

    review["guidelines"] = []
    review["retrieval_status"] = "missing_guideline"

    result = generate_explanation(review)

    assert result["source"] == "fallback"
    assert result["citations"] == []


def test_private_information_excluded():

    review = sample_review()

    review["name"] = "Example Person"
    review["id_number"] = "123456789"

    prompt = build_user_prompt(review)

    assert "Example Person" not in prompt
    assert "123456789" not in prompt