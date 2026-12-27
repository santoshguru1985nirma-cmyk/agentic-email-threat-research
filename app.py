import hashlib
import json
import time
import streamlit as st

from email import policy
from email.parser import BytesParser

from agent_workflow import run_investigation
from agent import MODEL_NAME


st.set_page_config(
    page_title="AI Email Threat Research Agent",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ AI Email Threat Research Agent")
st.caption(
    "LangGraph | Agentic AI | Local LLM | RAG | MCP"
)


# Initialize Streamlit session state
defaults = {
    "sender": "",
    "reply_to": "",
    "subject": "",
    "body": "",
    "last_report": None,
    "upload_digest": None
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# System information
with st.sidebar:

    st.header("System Information")

    st.success(f"Local LLM: {MODEL_NAME}")

    st.write("Workflow Engine: LangGraph")
    st.write("Vector Database: ChromaDB")
    st.write("Research Tools: MCP")
    st.write("Paid LLM API: Not required")

    st.divider()

    st.subheader("Investigation Pipeline")

    st.write("1. Email Preprocessing")
    st.write("2. RAG Retrieval")
    st.write("3. MCP Investigation")
    st.write("4. LLM Classification")
    st.write("5. Output Validation")
    st.write("6. Final Verdict / Manual Review")

    st.caption("Model and database run locally.")


# Email upload
uploaded = st.file_uploader(
    "Upload email file",
    type=["eml"]
)

if uploaded is not None:

    file_bytes = uploaded.getvalue()

    digest = hashlib.sha256(
        file_bytes
    ).hexdigest()

    # Parse only when a new file is uploaded
    if digest != st.session_state.upload_digest:

        try:

            message = BytesParser(
                policy=policy.default
            ).parsebytes(file_bytes)

            part = message.get_body(
                preferencelist=("plain", "html")
            )

            st.session_state.sender = str(
                message.get("From", "")
            )

            st.session_state.reply_to = str(
                message.get("Reply-To", "")
            )

            st.session_state.subject = str(
                message.get("Subject", "")
            )

            st.session_state.body = (
                part.get_content() if part else ""
            )

            st.session_state.upload_digest = digest
            st.session_state.last_report = None

        except Exception as error:

            st.error(
                f"Email parsing failed: "
                f"{type(error).__name__}"
            )

else:

    st.session_state.upload_digest = None


# Email investigation inputs
st.subheader("Email Investigation")

col1, col2 = st.columns(2)

with col1:

    sender = st.text_input(
        "Sender",
        key="sender"
    )

with col2:

    reply_to = st.text_input(
        "Reply-To",
        key="reply_to"
    )

subject = st.text_input(
    "Subject",
    key="subject"
)

body = st.text_area(
    "Email Content",
    key="body",
    height=250
)


# Identify the current input
input_digest = hashlib.sha256(
    json.dumps(
        [sender, reply_to, subject, body]
    ).encode("utf-8")
).hexdigest()


# Run the LangGraph workflow
if st.button("Analyze Email", type="primary"):

    st.session_state.last_report = None

    start = time.perf_counter()

    try:

        with st.spinner(
            "Executing LangGraph investigation..."
        ):

            state = run_investigation(
                subject,
                body,
                sender,
                reply_to
            )

        elapsed = time.perf_counter() - start

        # Retain only information needed by the UI
        st.session_state.last_report = {
            "input_digest": input_digest,
            "status": state.get("status"),
            "attempts": state.get("attempts", 0),
            "trace": state.get("trace", []),
            "verdict": state.get("verdict", {}),
            "error": state.get("error", ""),
            "historical_cases":
                state.get("historical_cases", []),
            "research_knowledge":
                state.get("research_knowledge", []),
            "mcp_findings":
                state.get("mcp_findings", {}),
            "body_truncated":
                state.get("email", {}).get(
                    "body_truncated", False
                ),
            "elapsed": elapsed
        }

    except Exception as error:

        st.error(
            f"Investigation failed: "
            f"{type(error).__name__}"
        )


# Retrieve previous investigation report
report = st.session_state.last_report


if report and report["input_digest"] != input_digest:

    st.info(
        "Email input has changed. "
        "Click Analyze Email to generate a new report."
    )


elif report:

    st.divider()

    st.header("Investigation Result")

    result = report["verdict"]

    # Workflow status metrics
    m1, m2, m3 = st.columns(3)

    m1.metric(
        "Workflow Status",
        report["status"].replace("_", " ").title()
    )

    m2.metric(
        "Classification Attempts",
        report["attempts"]
    )

    m3.metric(
        "Response Time",
        f"{report['elapsed']:.2f} sec"
    )


    # Successful classification
    if report["status"] == "completed" and result:

        category = result["category"]

        if category == "Phishing":

            st.error("Verdict: PHISHING")

        elif category == "Spam":

            st.warning("Verdict: SPAM")

        else:

            st.success("Verdict: LEGITIMATE")

        st.write(
            "Subcategory:",
            result["sub-category"]
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Phishing Score",
            result["phishing_score"]
        )

        c2.metric(
            "Spam Score",
            result["spam_score"]
        )

        c3.metric(
            "Legitimate Score",
            result["legitimate_score"]
        )

        st.progress(
            result["phishing_score"] / 100,
            text="Phishing"
        )

        st.progress(
            result["spam_score"] / 100,
            text="Spam"
        )

        st.progress(
            result["legitimate_score"] / 100,
            text="Legitimate"
        )

        st.caption(
            "Model-assigned classification scores, "
            "not calibrated probabilities."
        )

        st.subheader("Summary")
        st.text(result["summary"])


    # Manual review
    else:

        st.warning(
            "Investigation Requires Manual Review"
        )

        st.text(
            report["error"]
            or "Investigation could not be completed."
        )


    if report["body_truncated"]:

        st.info(
            "Email body was truncated for LLM analysis. "
            "The MCP investigation receives the "
            "original body."
        )


    # Workflow visualization
    st.divider()

    st.subheader("LangGraph Workflow Execution")

    node_names = {
        "preprocess": "Email Preprocessing",
        "rag": "RAG Knowledge Retrieval",
        "mcp": "MCP Investigation",
        "classify": "LLM Classification",
        "validate": "Output Validation",
        "retry": "Classification Retry",
        "finalize": "Final Verdict",
        "manual_review": "Manual Review"
    }

    workflow_rows = []

    for number, node in enumerate(
        report["trace"],
        start=1
    ):

        workflow_rows.append({
            "Step": number,
            "LangGraph Node": node,
            "Investigation Stage":
                node_names.get(node, node),
            "Execution": "Executed"
        })

    if workflow_rows:

        st.table(workflow_rows)


    # Investigation evidence
    st.divider()

    st.subheader("Investigation Evidence")

    tab1, tab2, tab3 = st.tabs([
        "MCP Findings",
        "Historical Cases",
        "Research Knowledge"
    ])


    # MCP evidence
    with tab1:

        findings = report["mcp_findings"]

        if findings:

            st.markdown("#### Agent Tool Selection")

            st.write(
                "Selection Mode:",
                findings.get(
                    "tool_selection_mode",
                    "Unavailable"
                )
            )

            st.write(
                "Model Requested Tools:",
                findings.get(
                    "model_requested_tools",
                    []
                )
            )

            st.markdown("#### Tool Execution History")

            history = findings.get(
                "tool_execution_history",
                []
            )

            if history:

                st.table(history)

            st.markdown("#### Sender Analysis")

            st.json(
                findings.get("sender_analysis", {})
            )

            u1, u2 = st.columns(2)

            u1.metric(
                "URLs Extracted",
                findings.get("url_count", 0)
            )

            u2.metric(
                "URLs Analyzed",
                findings.get("analyzed_url_count", 0)
            )

            st.markdown("#### URL Analysis")

            st.json(
                findings.get("url_analysis", [])
            )

            st.caption(
                "Local structural analysis only. "
                "No live URL visits or reputation lookup."
            )

        else:

            st.info("MCP findings unavailable.")


    # Historical RAG cases
    with tab2:

        historical_cases = report["historical_cases"]

        if historical_cases:

            st.write(
                f"Retrieved historical cases: "
                f"{len(historical_cases)}"
            )

            for case in historical_cases:

                st.json(case)

        else:

            st.info("No historical cases available.")


    # Research knowledge
    with tab3:

        knowledge = report["research_knowledge"]

        if knowledge:

            st.write(
                f"Research definitions retrieved: "
                f"{len(knowledge)}"
            )

            for item in knowledge:

                st.json(item)

        else:

            st.info("No research knowledge available.")


    # Structured JSON report
    st.divider()

    if result:

        with st.expander("View JSON Output"):

            st.json(result)

        st.download_button(
            "Download JSON Report",
            data=json.dumps(result, indent=4),
            file_name="email_verdict.json",
            mime="application/json"
        )

    st.caption(
        "Investigation results are intended for "
        "analyst decision support."
    )