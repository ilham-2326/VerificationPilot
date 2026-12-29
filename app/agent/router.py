ALLOWED_ACTIONS = {
    "request_new_photo",
    "request_current_document",
    "manual_review",
    "continue_checks"
}


def should_run_ocr(quality: dict) -> bool:

    return quality.get("passed") is True


def choose_action(
    quality: dict,
    validation: dict
) -> str:

    # Missing quality evidence
    if "passed" not in quality:
        return "manual_review"

    # Failed image quality
    if quality["passed"] is False:
        return "request_new_photo"

    if quality["passed"] is not True:
        return "manual_review"

    # Missing validation evidence
    if not validation:
        return "manual_review"

    action = validation.get("next_step")

    # Prevent unsupported actions
    if action not in ALLOWED_ACTIONS:
        return "manual_review"

    # Never label an unknown expiry as expired
    if (
        action == "request_current_document"
        and validation.get("expiry_status") != "expired"
    ):
        return "manual_review"

    return action