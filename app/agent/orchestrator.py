import json

from pathlib import Path
from dataclasses import asdict
from time import perf_counter

from chromadb.errors import ChromaError

from app.agent.state import AgentState

from app.agent.router import (
    should_run_ocr,
    choose_action
)

from app.tools.image_quality import analyse_image
from app.tools.ocr import analyse_document
from app.tools.validation import validate_fields

from app.tools.review import (
    identify_issues,
    get_supporting_guidelines
)

from app.llm.explainer import generate_explanation


def run_agent(image_path: str) -> dict:

    start_time = perf_counter()

    state = AgentState(
        filename=Path(image_path).name
    )

    # TOOL 1 — Image quality
    state.quality = analyse_image(image_path)

    state.tools_used.append("image_quality")

    # Decide whether OCR is necessary
    if should_run_ocr(state.quality):

        # TOOL 2 — OCR
        ocr = analyse_document(image_path)

        state.tools_used.append("ocr")

        # TOOL 3 — Validation
        state.validation = validate_fields(
            ocr["fields"]
        )

        state.tools_used.append("validation")

        # Identify issues using Day 5 logic
        state.issues = identify_issues(
            state.quality,
            state.validation
        )

    else:

        # Skip OCR and validation
        state.issues = list(
            state.quality.get("issues", [])
        )

    # ROUTING
    state.next_step = choose_action(
        state.quality,
        state.validation
    )

    # TOOL 4 — Guideline retrieval
    state.tools_used.append("retrieval")

    try:

        if not state.issues:
            raise LookupError("No supporting issue.")

        state.guidelines = get_supporting_guidelines(
            state.issues
        )

        if not state.guidelines:
            raise LookupError("No guidelines found.")

        state.retrieval_status = "success"

    except (LookupError, ValueError, RuntimeError, ChromaError):

        state.guidelines = []
        state.retrieval_status = "missing_guideline"
        state.next_step = "manual_review"

    # TOOL 5 — Explanation
    explanation = generate_explanation(
        asdict(state)
    )

    state.tools_used.append("explanation")

    state.explanation = explanation["explanation"]

    state.citations = explanation["citations"]

    state.source = explanation["source"]

    # Convert state into a dictionary
    result = asdict(state)

    # Record execution time
    result["processing_time_seconds"] = round(
        perf_counter() - start_time,
        3
    )

    return result


if __name__ == "__main__":

    result = run_agent(
        "data/synthetic/blurry.png"
    )

    print(json.dumps(result, indent=4))