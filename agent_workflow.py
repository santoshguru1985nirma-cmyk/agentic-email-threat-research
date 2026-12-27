import time

from project_logging import logger

from langgraph.graph import StateGraph, START, END

from agent_state import EmailState
from config import MAX_CLASSIFICATION_ATTEMPTS

from agent_nodes import (
    preprocess_node,
    rag_node,
    mcp_node,
    classify_node,
    validate_node,
    retry_node,
    finalize_node,
    manual_review_node
)


MAX_ATTEMPTS = MAX_CLASSIFICATION_ATTEMPTS

# Conditional routing: operational failures
def route_after_node(state: EmailState):

    if state.get("error"):
        return "manual_review"

    return "continue"


# Conditional routing: classification validation
def route_after_validation(state: EmailState):

    if not state.get("validation_error"):
        return "finalize"

    if state.get("attempts", 0) < MAX_ATTEMPTS:
        return "retry"

    return "manual_review"


# Create graph
workflow = StateGraph(EmailState)


# Register nodes
workflow.add_node(
    "preprocess", preprocess_node
)

workflow.add_node(
    "rag", rag_node
)

workflow.add_node(
    "mcp", mcp_node
)

workflow.add_node(
    "classify", classify_node
)

workflow.add_node(
    "validate", validate_node
)

workflow.add_node(
    "retry", retry_node
)

workflow.add_node(
    "finalize", finalize_node
)

workflow.add_node(
    "manual_review", manual_review_node
)


# Start workflow
workflow.add_edge(
    START, "preprocess"
)


# Conditional edges
workflow.add_conditional_edges(
    "preprocess",
    route_after_node,
    {
        "continue": "rag",
        "manual_review": "manual_review"
    }
)

workflow.add_conditional_edges(
    "rag",
    route_after_node,
    {
        "continue": "mcp",
        "manual_review": "manual_review"
    }
)

workflow.add_conditional_edges(
    "mcp",
    route_after_node,
    {
        "continue": "classify",
        "manual_review": "manual_review"
    }
)

workflow.add_conditional_edges(
    "classify",
    route_after_node,
    {
        "continue": "validate",
        "manual_review": "manual_review"
    }
)


# Decide whether to finalize or retry
workflow.add_conditional_edges(
    "validate",
    route_after_validation,
    {
        "finalize": "finalize",
        "retry": "retry",
        "manual_review": "manual_review"
    }
)


# Retry loop
workflow.add_edge(
    "retry", "classify"
)


# Final endpoints
workflow.add_edge(
    "finalize", END
)

workflow.add_edge(
    "manual_review", END
)


# Compile LangGraph workflow
graph = workflow.compile()


# Execute investigation and return complete state
def run_investigation(
    subject,
    body,
    sender="",
    reply_to=""
):

    start = time.perf_counter()

    logger.info("Investigation started")

    initial_state = {
        "subject": subject,
        "body": body,
        "sender": sender,
        "reply_to": reply_to,
        "attempts": 0,
        "error": "",
        "validation_error": "",
        "status": "running",
        "trace": []
    }

    try:

        result = graph.invoke(initial_state)

    except Exception as error:

        logger.error(
            "Workflow failed | error_type=%s",
            type(error).__name__
        )

        raise

    elapsed = time.perf_counter() - start

    findings = result.get(
        "mcp_findings", {}
    )

    logger.info(
        "Workflow completed | status=%s | "
        "attempts=%s | elapsed=%.2fs",
        result.get("status"),
        result.get("attempts", 0),
        elapsed
    )

    logger.info(
        "Execution trace: %s",
        " -> ".join(
            result.get("trace", [])
        )
    )

    logger.info(
        "Tool selection mode: %s",
        findings.get(
            "tool_selection_mode",
            "Not applicable"
        )
    )

    if result.get("status") == "manual_review":

        logger.warning(
            "Investigation routed to manual review"
        )

    return result

# Preserve existing classification interface
def classify_email(
    subject,
    body,
    sender="",
    reply_to=""
):

    result = run_investigation(
        subject,
        body,
        sender,
        reply_to
    )

    if result["status"] == "manual_review":

        raise ValueError(
            "Classification requires manual review: "
            + result["error"]
        )

    return result["verdict"]