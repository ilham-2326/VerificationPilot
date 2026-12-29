from dataclasses import dataclass, field


@dataclass
class AgentState:

    filename: str

    quality: dict = field(default_factory=dict)

    validation: dict = field(default_factory=dict)

    issues: list[str] = field(default_factory=list)

    guidelines: list[dict] = field(default_factory=list)

    next_step: str = "manual_review"

    retrieval_status: str = "pending"

    explanation: str = ""

    citations: list[str] = field(default_factory=list)

    source: str = "pending"

    tools_used: list[str] = field(default_factory=list)