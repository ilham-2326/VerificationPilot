#defines the expected response to structure 
from typing import Literal

from pydantic import BaseModel


class ReviewResponse(BaseModel):

    filename: str

    quality: dict

    validation: dict

    issues: list[str]

    guidelines: list[dict]

    next_step: Literal[
        "request_new_photo",
        "request_current_document",
        "manual_review",
        "continue_checks"
    ]

    retrieval_status: str

    explanation: str

    citations: list[str]

    source: str

    tools_used: list[str]

    processing_time_seconds: float