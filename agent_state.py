from typing_extensions import TypedDict


class EmailState(TypedDict, total=False):

    # Original email input
    subject: str
    body: str
    sender: str
    reply_to: str

    # Processed email
    email: dict

    # RAG retrieval
    historical_cases: list[dict]
    research_knowledge: list[dict]

    # MCP evidence
    mcp_findings: dict

    # LLM interaction
    messages: list[dict]
    raw_output: str

    # Final classification
    verdict: dict

    # Workflow control
    attempts: int
    validation_error: str
    error: str
    status: str

    # Execution history
    trace: list[str]