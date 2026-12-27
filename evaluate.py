import json
import time
from pathlib import Path

import pandas as pd

from agent_workflow import run_investigation

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)


BASE_DIR = Path(__file__).resolve().parent

EVALUATION_DIR = (
    BASE_DIR / "data" / "evaluation"
)


# Separate output files for the final workflow
RESULTS_FILE = (
    EVALUATION_DIR / "evaluation_results_agentic.csv"
)

MATRIX_FILE = (
    EVALUATION_DIR / "confusion_matrix_agentic.csv"
)

REPORT_FILE = (
    EVALUATION_DIR / "classification_report_agentic.csv"
)

SUMMARY_FILE = (
    EVALUATION_DIR / "evaluation_summary_agentic.json"
)


# Load synthetic evaluation emails
synthetic = pd.read_csv(
    EVALUATION_DIR / "synthetic_test_emails.csv",
    keep_default_na=False
)

synthetic["source"] = "synthetic"


# Load real evaluation emails
real = pd.read_csv(
    EVALUATION_DIR / "real_test_emails.csv",
    keep_default_na=False
)


# Use manually verified emails only
real = real[
    real["review_status"] == "verified"
].copy()

real["expected_category"] = real["category"]

real["expected_subcategory"] = real["subcategory"]

real["source"] = "real"


# Combine evaluation datasets
df = pd.concat(
    [synthetic, real],
    ignore_index=True
).fillna("")


if df.empty:
    raise ValueError("Evaluation dataset is empty")


print("Total evaluation emails:", len(df))

print("Workflow: LangGraph + RAG + MCP + Ollama")

print("\nDataset distribution:")

print(df["expected_category"].value_counts())


results = []


# Evaluate each email
for i, row in df.iterrows():

    print("\n" + "=" * 60)

    print(f"Testing email {i + 1}/{len(df)}")

    print("Email ID:", row["email_id"])

    start = time.perf_counter()


    # Initialize evaluation fields
    predicted_category = "Manual Review"
    predicted_subcategory = "Unclassified"

    status = "failed"

    workflow_status = "error"

    classification_attempts = None

    selection_mode = "Not Recorded"

    requested_tools = []

    tool_history = []

    workflow_trace = []

    error_message = ""


    try:

        # Run the complete LangGraph workflow
        state = run_investigation(
            subject=str(row["subject"]),
            body=str(row["body"]),
            sender=str(row.get("sender", "")),
            reply_to=str(row.get("reply_to", ""))
        )


        workflow_status = state.get(
            "status", "unknown"
        )

        classification_attempts = state.get(
            "attempts", 0
        )

        workflow_trace = state.get(
            "trace", []
        )


        # Capture MCP and agentic performance
        findings = state.get(
            "mcp_findings", {}
        )

        selection_mode = findings.get(
            "tool_selection_mode",
            "Not Recorded"
        )

        requested_tools = findings.get(
            "model_requested_tools", []
        )

        tool_history = findings.get(
            "tool_execution_history", []
        )


        # Successful classification
        if workflow_status == "completed":

            verdict = state["verdict"]

            predicted_category = verdict["category"]

            predicted_subcategory = verdict[
                "sub-category"
            ]

            status = "success"


        # Manual review
        else:

            error_message = state.get(
                "error",
                "Manual review required"
            )


    except Exception as error:

        error_message = (
            f"Evaluation error: "
            f"{type(error).__name__}"
        )

        print(error_message)


    elapsed = round(
        time.perf_counter() - start,
        2
    )


    # Store evaluation result
    result = {
        "email_id": row["email_id"],

        "source": row["source"],

        "expected_category":
            row["expected_category"],

        "predicted_category":
            predicted_category,

        "expected_subcategory":
            row["expected_subcategory"],

        "predicted_subcategory":
            predicted_subcategory,

        "category_correct": (
            row["expected_category"]
            == predicted_category
        ),

        "subcategory_correct": (
            row["expected_category"]
            == predicted_category
            and row["expected_subcategory"]
            == predicted_subcategory
        ),

        "analysis_time": elapsed,

        "status": status,

        "workflow_status": workflow_status,

        "classification_attempts":
            classification_attempts,

        "tool_selection_mode":
            selection_mode,

        "model_requested_tools":
            ", ".join(requested_tools),

        "model_tool_request_count":
            len(requested_tools),

        "mcp_tool_execution_count":
            len(tool_history),

        "workflow_trace":
            " -> ".join(workflow_trace),

        "error": error_message
    }


    results.append(result)


    print(
        "Expected:",
        row["expected_category"]
    )

    print(
        "Predicted:",
        predicted_category
    )

    print(
        "Subcategory:",
        predicted_subcategory
    )

    print(
        "Correct:",
        result["category_correct"]
    )

    print(
        "Workflow status:",
        workflow_status
    )

    print(
        "Classification attempts:",
        classification_attempts
    )

    print(
        "Tool selection mode:",
        selection_mode
    )

    print(
        "Model requested tools:",
        requested_tools
    )

    print(
        "Time:",
        elapsed,
        "seconds"
    )


    # Save progress after every email
    pd.DataFrame(results).to_csv(
        RESULTS_FILE,
        index=False
    )


# Calculate final evaluation metrics
results_df = pd.DataFrame(results)

y_true = results_df["expected_category"]

y_pred = results_df["predicted_category"]

labels = [
    "Phishing",
    "Spam",
    "Legitimate",
    "Manual Review"
]

total = len(results_df)


category_accuracy = round(
    accuracy_score(y_true, y_pred) * 100,
    2
)

subcategory_accuracy = round(
    results_df["subcategory_correct"].mean() * 100,
    2
)

average_time = round(
    results_df["analysis_time"].mean(),
    2
)

valid_verdict_rate = round(
    (results_df["status"] == "success").mean() * 100,
    2
)

manual_review_rate = round(
    (y_pred == "Manual Review").mean() * 100,
    2
)


# Agentic AI performance metrics
recorded_modes = [
    "Model Requested",
    "Model Requested + Mandatory Checks",
    "Deterministic Fallback"
]

selection_results = results_df[
    results_df["tool_selection_mode"].isin(
        recorded_modes
    )
]

recorded_count = len(selection_results)

model_requested_count = int(
    (
        selection_results["model_tool_request_count"]
        > 0
    ).sum()
)

fallback_count = int(
    (
        selection_results["tool_selection_mode"]
        == "Deterministic Fallback"
    ).sum()
)

hybrid_count = int(
    (
        selection_results["tool_selection_mode"]
        == "Model Requested + Mandatory Checks"
    ).sum()
)


def percentage(count, denominator):

    if denominator == 0:
        return None

    return round(
        count / denominator * 100,
        2
    )


model_selection_rate = percentage(
    model_requested_count,
    recorded_count
)

fallback_rate = percentage(
    fallback_count,
    recorded_count
)

hybrid_rate = percentage(
    hybrid_count,
    recorded_count
)


# Average attempts for emails reaching classification
classified_runs = results_df[
    results_df["classification_attempts"] > 0
]

average_attempts = (
    round(
        classified_runs[
            "classification_attempts"
        ].mean(),
        2
    )
    if not classified_runs.empty
    else None
)


# Classification report
report = classification_report(
    y_true,
    y_pred,
    labels=[
        "Phishing",
        "Spam",
        "Legitimate"
    ],
    zero_division=0,
    output_dict=True
)

pd.DataFrame(report).transpose().to_csv(
    REPORT_FILE
)


# Confusion matrix
matrix = confusion_matrix(
    y_true,
    y_pred,
    labels=labels
)

matrix_df = pd.DataFrame(
    matrix,
    index=labels,
    columns=labels
)

matrix_df.to_csv(MATRIX_FILE)


# Accuracy by dataset source
source_accuracy = (
    results_df.groupby("source")[
        "category_correct"
    ].mean() * 100
).round(2)


# Store final evaluation summary
summary = {
    "total_emails": total,

    "category_accuracy": category_accuracy,

    "subcategory_accuracy":
        subcategory_accuracy,

    "average_response_time_seconds":
        average_time,

    "valid_verdict_rate":
        valid_verdict_rate,

    "manual_review_rate":
        manual_review_rate,

    "macro_f1_score": round(
        report["macro avg"]["f1-score"], 4
    ),

    "weighted_f1_score": round(
        report["weighted avg"]["f1-score"], 4
    ),

    "recorded_tool_selections":
        recorded_count,

    "unrecorded_tool_selections":
        total - recorded_count,

    "model_requested_count":
        model_requested_count,

    "model_tool_selection_success_rate":
        model_selection_rate,

    "deterministic_fallback_count":
        fallback_count,

    "deterministic_fallback_rate":
        fallback_rate,

    "hybrid_selection_rate":
        hybrid_rate,

    "average_classification_attempts":
        average_attempts,

    "accuracy_by_source":
        source_accuracy.to_dict()
}


with open(
    SUMMARY_FILE,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        summary,
        f,
        indent=4
    )


# Display final metrics
print("\n===== FINAL EVALUATION SUMMARY =====")

for key, value in summary.items():

    print(
        key.replace("_", " ").title()
        + ":",
        value
    )


print("\n===== CLASSIFICATION REPORT =====")

print(classification_report(
    y_true,
    y_pred,
    labels=[
        "Phishing",
        "Spam",
        "Legitimate"
    ],
    zero_division=0
))


print("\n===== CONFUSION MATRIX =====")

print(matrix_df)


print("\n===== TOOL SELECTION DISTRIBUTION =====")

print(
    results_df[
        "tool_selection_mode"
    ].value_counts()
)


print("\n===== ACCURACY BY DATASET SOURCE =====")

print(source_accuracy)


print("\nEvaluation completed successfully.")

print("Results saved to:", EVALUATION_DIR)