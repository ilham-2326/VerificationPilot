import json 
from pathlib import Path 

from app.tools.image_quality import analyse_image 
from app.tools.ocr import analyse_document
from app.tools.validation import validate_fields
from app.tools.retrieval import retrieve_guidelines

ISSUE_QUERIES = {
    "blurry":
        "The document photograph is blurry and out of focus.",

    "too_dark":
        "The document image is too dark to read.",

    "too_bright":
        "The document image is overexposed.",

    "possible_glare":
        "Reflections obscure the document information.",

    "low_resolution":
        "The document image has insufficient resolution.",

    "missing_expiry_date":
        "The expiry date is missing or unreadable.",

    "missing_fields":
        "Required document information is missing.",

    "expired":
        "The document expiry date has already passed.",

    "invalid_dob":
        "The extracted date of birth is invalid or in the future.",

    "date_conflict":
        "The expiry date occurs before the date of birth.",

    "invalid_expiry":
        "The extracted expiry date is invalid.",

    "continue_checks":
        "Preliminary document quality and field checks passed."
}

def identify_issues(
    quality: dict,
    validation: dict
) -> list[str]:

    issues = list(quality["issues"])

    missing = validation["missing_fields"]

    if validation["date_conflict"]:

        issues.append("date_conflict")

    if validation["dob_status"] in [
        "invalid",
        "future_date"
    ]:

        issues.append("invalid_dob")

    if "expiry_date" in missing:

        issues.append("missing_expiry_date")

    if any(
        field != "expiry_date"
        for field in missing
    ):

        issues.append("missing_fields")

    if (
        validation["expiry_status"] == "unknown"
        and "expiry_date" not in missing
        and not validation["date_conflict"]
    ):

        issues.append("invalid_expiry")

    if (
        validation["expiry_status"] == "expired"
        and quality["passed"]
        and validation["next_step"]
        == "request_current_document"
    ):

        issues.append("expired")

    if (
        not issues
        and validation["next_step"] == "continue_checks"
    ):

        issues.append("continue_checks")

    return list(dict.fromkeys(issues))
def get_supporting_guidelines(
    issues: list[str]
) -> list[dict]:

    evidence = []

    for issue in issues:

        query = ISSUE_QUERIES.get(issue)

        if query is None:
            raise ValueError(
                f"Unsupported issue: {issue}"
            )

        results = retrieve_guidelines(
            query=query,
            top_k=1,
            issue=issue
        )

        if not results:
            raise LookupError(
                f"No guideline found for {issue}"
            )

        evidence.append(results[0])

    return evidence
def review_document(image_path: str) -> dict:

    # Day 2 - Image quality
    quality = analyse_image(image_path)

    # Day 3 - OCR
    ocr = analyse_document(image_path)

    # Day 4 - Validation
    validation = validate_fields(
        ocr["fields"]
    )

    # Day 5 - Identify issues
    issues = identify_issues(
        quality,
        validation
    )

    # Start with the Day 4 decision
    next_step = validation["next_step"]

    # Quality failures require a new photo unless
    # the evidence already requires human review
    if (
        not quality["passed"]
        and next_step != "manual_review"
    ):

        next_step = "request_new_photo"

    # Retrieve supporting guidelines
    try:

        guidelines = get_supporting_guidelines(
            issues
        )

        retrieval_status = "success"

    except (LookupError, ValueError):

        guidelines = []
        retrieval_status = "missing_guideline"
        next_step = "manual_review"

    return {
        "filename": Path(image_path).name,
        "quality_passed": quality["passed"],
        "issues": issues,
        "validation": validation,
        "next_step": next_step,
        "retrieval_status": retrieval_status,
        "guidelines": guidelines
    }
if __name__ == "__main__":

    folder = Path("data/synthetic")

    for image_path in sorted(folder.glob("*.png")):

        result = review_document(
            str(image_path)
        )

        print(json.dumps(result, indent=4))