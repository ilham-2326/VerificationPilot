import json

from app.tools.review import review_document
from app.llm.explainer import generate_explanation


def run_rag(image_path: str) -> dict:

    # Existing Day 5 pipeline
    review = review_document(image_path)

    # Day 6 generation
    explanation = generate_explanation(review)

    return {
        "filename": review["filename"],
        "issues": review["issues"],
        "next_step": review["next_step"],
        "explanation": explanation["explanation"],
        "citations": explanation["citations"],
        "source": explanation["source"]
    }


if __name__ == "__main__":

    result = run_rag(
        "data/synthetic/blurry.png"
    )

    print(json.dumps(result, indent=4))