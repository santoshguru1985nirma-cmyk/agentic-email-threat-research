import time
import pandas as pd

from agent import classify_email

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# Load synthetic evaluation emails
synthetic = pd.read_csv(
    "data/evaluation/synthetic_test_emails.csv",
    keep_default_na=False
)

# Load real evaluation emails
real = pd.read_csv(
    "data/evaluation/real_test_emails.csv",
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

print("Total evaluation emails:", len(df))

results = []

# Evaluate each email
for i, row in df.iterrows():

    print("\n" + "=" * 50)

    print(f"Testing email {i + 1}/{len(df)}")

    print("Email ID:", row["email_id"])

    start = time.time()

    try:

        verdict = classify_email(
            subject=str(row["subject"]),
            body=str(row["body"]),
            sender=str(row.get("sender", "")),
            reply_to=str(row.get("reply_to", ""))
        )

        predicted_category = verdict["category"]

        predicted_subcategory = verdict["sub-category"]

        status = "success"

    except Exception as error:

        print("Error:", error)

        predicted_category = "Manual Review"
        predicted_subcategory = "Unclassified"

        status = "failed"

    elapsed = round(time.time() - start, 2)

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
        "status": status
    }

    results.append(result)

    print("Expected:", row["expected_category"])

    print("Predicted:", predicted_category)

    print("Correct:", result["category_correct"])

    print("Time:", elapsed, "seconds")

    # Save progress after every email
    pd.DataFrame(results).to_csv(
        "data/evaluation/evaluation_results.csv",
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

print("\n===== EVALUATION SUMMARY =====")

print("Total emails:", len(results_df))

print(
    "Category accuracy:",
    round(accuracy_score(y_true, y_pred) * 100, 2),
    "%"
)

print(
    "Subcategory accuracy:",
    round(
        results_df["subcategory_correct"].mean() * 100,
        2
    ),
    "%"
)

print(
    "Average response time:",
    round(results_df["analysis_time"].mean(), 2),
    "seconds"
)

print(
    "Valid verdict rate:",
    round(
        (results_df["status"] == "success").mean() * 100,
        2
    ),
    "%"
)

print("\nClassification Report:")

print(classification_report(
    y_true,
    y_pred,
    labels=["Phishing", "Spam", "Legitimate"],
    zero_division=0
))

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

print("\nConfusion Matrix:")

print(matrix_df)

matrix_df.to_csv(
    "data/evaluation/confusion_matrix.csv"
)

print("\nAccuracy by dataset source:")

print(
    results_df.groupby("source")[
        "category_correct"
    ].mean() * 100
)

print("\nEvaluation completed successfully.")