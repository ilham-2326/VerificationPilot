from unittest.mock import patch

from app.agent.router import (
    should_run_ocr,
    choose_action
)

from app.agent.orchestrator import run_agent


def test_skip_ocr():

    assert should_run_ocr({"passed": False}) is False


def test_run_ocr():

    assert should_run_ocr({"passed": True}) is True


def test_bad_quality():

    result = choose_action(
        {"passed": False},
        {}
    )

    assert result == "request_new_photo"


def test_missing_validation():

    result = choose_action(
        {"passed": True},
        {}
    )

    assert result == "manual_review"


def test_expired_document():

    result = choose_action(
        {"passed": True},
        {
            "next_step": "request_current_document",
            "expiry_status": "expired"
        }
    )

    assert result == "request_current_document"


def test_unknown_expiry():

    result = choose_action(
        {"passed": True},
        {
            "next_step": "request_current_document",
            "expiry_status": "unknown"
        }
    )

    assert result == "manual_review"


def test_unsupported_action():

    result = choose_action(
        {"passed": True},
        {"next_step": "approve_identity"}
    )

    assert result == "manual_review"


def test_continue_checks():

    result = choose_action(
        {"passed": True},
        {"next_step": "continue_checks"}
    )

    assert result == "continue_checks"


@patch("app.agent.orchestrator.generate_explanation")
@patch("app.agent.orchestrator.get_supporting_guidelines")
@patch("app.agent.orchestrator.analyse_document")
@patch("app.agent.orchestrator.analyse_image")
def test_agent_skips_ocr(
    mock_quality,
    mock_ocr,
    mock_retrieval,
    mock_explanation
):

    mock_quality.return_value = {
        "passed": False,
        "issues": ["blurry"]
    }

    mock_retrieval.return_value = [
        {"guideline_id": "Q-01"}
    ]

    mock_explanation.return_value = {
        "explanation": "Retake the photograph.",
        "citations": ["Q-01"],
        "source": "llm"
    }

    result = run_agent("example.png")

    mock_ocr.assert_not_called()

    assert result["next_step"] == "request_new_photo"

    assert "ocr" not in result["tools_used"]