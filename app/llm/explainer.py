#gemnerate explanations 
from groq import APIError 

from app.llm.client import generate_text 
from app.llm.prompts import(
    SYSTEM_PROMPT,
    build_user_prompt
)
FALLBACK_MESSAGES = {
    "request_new_photo":
        "Please submit a clearer photograph of the document.",

    "request_current_document":
        "Please submit a current document.",

    "manual_review":
        "The document needs further review by a specialist.",

    "continue_checks":
        "The preliminary checks are complete. "
        "You may continue to the next stage."
}
def generate_explanation(review:dict)-> dict:
    next_step= review["next_step"]

    #extract acc guidelines IDS
    citations = [
        item["guideline_id"]
        for item in review["guidelines"]
    ]
    # Avoid generating unsupported explanations
    if (
        review["retrieval_status"] != "success"
        or not review["guidelines"]
    ):

        return {
            "explanation": FALLBACK_MESSAGES["manual_review"],
            "citations": [],
            "source": "fallback"
        }

    try:

        prompt = build_user_prompt(review)

        explanation = generate_text(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=prompt
        )

        source = "llm"

    except (APIError, ValueError):

        explanation = FALLBACK_MESSAGES[next_step]

        source = "fallback"

    return {
        "explanation": explanation,
        "citations": citations,
        "source": source
    }