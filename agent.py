import asyncio
import json

from pathlib import Path
from typing import Literal

from ollama import Client
from pydantic import BaseModel

from combined_rag import retrieve_context
from mcp_client import investigate_email

from config import (
    MODEL_NAME,
    OLLAMA_BASE_URL,
    MAX_BODY_CHARS,
    RAG_TOP_K,
    MAX_CLASSIFICATION_ATTEMPTS,
    MODEL_CONTEXT_SIZE,
    CLASSIFICATION_MAX_TOKENS
)

BASE_DIR = Path(__file__).resolve().parent

client = Client(
    host=OLLAMA_BASE_URL
)

client = Client(
    host="http://localhost:11434"
)


# Load system prompt
SYSTEM_PROMPT = (
    BASE_DIR / "prompts" / "system_prompt.txt"
).read_text(encoding="utf-8")


# Load research skill
SKILL = (
    BASE_DIR / "skills" /
    "email-research" / "SKILL.md"
).read_text(encoding="utf-8")


# Define the expected JSON structure
class EmailVerdict(BaseModel):

    summary: str
    phishing_score: int
    spam_score: int
    legitimate_score: int

    category: Literal[
        "Phishing",
        "Spam",
        "Legitimate"
    ]

    sub_category: str


# Load approved taxonomy
with open(
    BASE_DIR / "data" / "knowledge.json",
    encoding="utf-8"
) as f:
    taxonomy = json.load(f)

ALLOWED_SUBCATEGORIES = {
    "Phishing": {"Other"},
    "Spam": {"Other"},
    "Legitimate": {"Other"}
}

for record in taxonomy:

    ALLOWED_SUBCATEGORIES[
        record["category"]
    ].add(record["subcategory"])


# Validate classification
def validate_verdict(verdict):

    scores = {
        "Phishing": verdict["phishing_score"],
        "Spam": verdict["spam_score"],
        "Legitimate": verdict["legitimate_score"]
    }

    if any(
        score < 0 or score > 100
        for score in scores.values()
    ):
        raise ValueError("Invalid score range")

    if sum(scores.values()) != 100:
        raise ValueError("Scores must total 100")

    highest = max(scores.values())

    winners = [
        category
        for category, score in scores.items()
        if score == highest
    ]

    if len(winners) != 1:
        raise ValueError("Tied classification scores")

    if verdict["category"] != winners[0]:
        raise ValueError("Category does not match scores")

    if (
        verdict["sub_category"]
        not in ALLOWED_SUBCATEGORIES[verdict["category"]]
    ):
        raise ValueError("Invalid subcategory")


# Main classification function
def classify_email(
    subject,
    body,
    sender="",
    reply_to=""
):

    # Limit long content for an 8 GB laptop
    limited_body = body[:3500]

    email = {
        "subject": subject,
        "sender": sender,
        "reply_to": reply_to,
        "body": limited_body,
        "body_truncated": len(body) > 3500
    }

    # Step 1: Retrieve RAG context
    print("Retrieving research knowledge...")

    query = f"{subject}\n{limited_body}"

    context = retrieve_context(query, top_k=3)

    # Keep historical context compact
    historical_cases = [
        {
            "id": case["id"],
            "category": case["metadata"]["category"],
            "subcategory": case["metadata"]["subcategory"],
            "analyst_reason":
                case["metadata"]["analyst_reason"][:250]
        }
        for case in context["historical_cases"]
    ]

    # Keep research definitions compact
    knowledge = [
        {
            "id": item["id"],
            "definition": item["document"][:600]
        }
        for item in context["research_knowledge"]
    ]

    # Step 2: MCP investigation
    print("Executing MCP research tools...")

    findings = asyncio.run(
        investigate_email(
            sender,
            reply_to,
            body
        )
    )

    # Keep large URL lists out of the LLM context
    compact_findings = {
        "sender_analysis": findings["sender_analysis"],
        "url_count":
            findings["url_extraction"]["url_count"],
        "analyzed_url_count":
            findings["analyzed_url_count"],
        "url_analysis": []
    }

    for item in findings["url_analysis"]:

        compact_findings["url_analysis"].append({
            key: (
                value[:200]
                if isinstance(value, str)
                else value
            )
            for key, value in item.items()
        })

    # Step 3: Combine investigation context
    analysis_input = {
        "email": email,
        "historical_cases": historical_cases,
        "research_knowledge": knowledge,
        "mcp_findings": compact_findings
    }

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT + "\n\n" + SKILL
        },
        {
            "role": "user",
            "content": json.dumps(analysis_input)
        }
    ]

    # Step 4: Generate classification
    print("Generating AI classification...")

    last_error = None

    # Retry once if the scores are inconsistent
    for attempt in range(2):

        response = client.chat(
            model=MODEL_NAME,
            messages=messages,
            format=EmailVerdict.model_json_schema(),
            options={
                "temperature": 0,
                "num_ctx": 4096,
                "num_predict": 512
            }
        )

        raw_output = response.message.content

        try:

            verdict = (
                EmailVerdict.model_validate_json(raw_output)
                .model_dump()
            )

            validate_verdict(verdict)

            # Preserve your original JSON field name
            verdict["sub-category"] = verdict.pop(
                "sub_category"
            )

            return verdict

        except ValueError as error:

            last_error = error

            messages.extend([
                {
                    "role": "assistant",
                    "content": raw_output
                },
                {
                    "role": "user",
                    "content": (
                        f"Your output is invalid: {error}. "
                        "Correct the JSON verdict."
                    )
                }
            ])

    raise ValueError(
        f"Classification requires manual review: "
        f"{last_error}"
    )