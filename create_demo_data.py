import json
import pandas as pd

from pathlib import Path
from email.message import EmailMessage


BASE_DIR = Path(__file__).resolve().parent

DEMO_DIR = BASE_DIR / "data" / "demo"

SAMPLE_DIR = DEMO_DIR / "sample_emails"

SAMPLE_DIR.mkdir(parents=True, exist_ok=True)


# Load approved taxonomy
with open(
    BASE_DIR / "data" / "knowledge.json",
    encoding="utf-8"
) as f:

    taxonomy = json.load(f)


def approved_subcategory(category, requested):

    for record in taxonomy:

        if (
            record["category"].casefold()
            == category.casefold()
            and record["subcategory"].casefold()
            == requested.casefold()
        ):

            return record["subcategory"]

    print(
        f"Review subtype: {category}/{requested}. "
        "Using Other."
    )

    return "Other"


# Synthetic historical research cases
cases = [

    (
        "Phishing",
        "Fileshare",
        "Shared project document",
        "A document notification claims to share "
        "a file through an unfamiliar domain.",
        "Unverified file-sharing notification."
    ),

    (
        "Phishing",
        "Password reset",
        "Account password verification",
        "The sender claims an account is locked "
        "and requests password verification.",
        "Credential-related request with urgency."
    ),

    (
        "Phishing",
        "Invoice themed fraud",
        "Updated payment instructions",
        "A purported supplier requests payment "
        "using changed bank details.",
        "Unverified change in payment instructions."
    ),

    (
        "Phishing",
        "Shipping Fraud",
        "Delivery confirmation required",
        "An unexpected delivery notification "
        "requests additional personal information.",
        "Unexpected shipping-themed request."
    ),

    (
        "Spam",
        "Moneymaking",
        "Business income opportunity",
        "Unsolicited advertisement promising "
        "unrealistic income with minimal effort.",
        "Unsolicited financial promotion."
    ),

    (
        "Spam",
        "Meds",
        "Special medicine offers",
        "Unrequested advertisement for "
        "discounted medical products.",
        "Unsolicited medicine promotion."
    ),

    (
        "Spam",
        "B2B",
        "Marketing services proposal",
        "Unrequested bulk marketing message "
        "offering business promotion services.",
        "Unsolicited commercial outreach."
    ),

    (
        "Spam",
        "Advance Fee Fraud",
        "Unexpected prize notification",
        "A message claims the recipient has won "
        "a prize but requests an advance fee.",
        "Unexpected prize and advance-fee request."
    ),

    (
        "Legitimate",
        "Business Communication",
        "Quarterly planning schedule",
        "Please review the quarterly planning "
        "schedule before our discussion.",
        "Routine business communication."
    ),

    (
        "Legitimate",
        "Notification",
        "Maintenance completed",
        "The scheduled system maintenance "
        "has been completed successfully.",
        "Routine informational notification."
    ),

    (
        "Legitimate",
        "Business Communication",
        "Project status report",
        "The project status report has been "
        "reviewed during the team discussion.",
        "Normal project-related communication."
    ),

    (
        "Legitimate",
        "Notification",
        "Meeting reminder",
        "Reminder that the team meeting "
        "will take place tomorrow.",
        "Routine meeting notification."
    )
]


rows = []

for i, case in enumerate(cases, start=1):

    category, subcategory, subject, body, reason = case

    rows.append({
        "email_id": f"DEMO_KB_{i:03d}",
        "subject": subject,
        "body": body,
        "category": category,
        "subcategory": approved_subcategory(
            category,
            subcategory
        ),
        "analyst_reason": reason,
        "source": "Synthetic Demo",
        "review_status": "pending"
    })


df = pd.DataFrame(rows)

output_file = DEMO_DIR / "historical_cases.csv"

df.to_csv(output_file, index=False)


# Independent sample emails for demonstration
samples = [

    {
        "filename": "phishing_example.eml",
        "sender": "notice@example.com",
        "reply_to": "contact@example.net",
        "subject": "Document review request",
        "body": (
            "An unexpected document-access request "
            "has been received. Test link: "
            "https://files.example.invalid/review"
        )
    },

    {
        "filename": "spam_example.eml",
        "sender": "promotion@example.com",
        "reply_to": "promotion@example.com",
        "subject": "Exclusive income promotion",
        "body": (
            "Unsolicited promotion for an "
            "unrealistic income opportunity."
        )
    },

    {
        "filename": "legitimate_example.eml",
        "sender": "colleague@example.com",
        "reply_to": "colleague@example.com",
        "subject": "Monthly review meeting",
        "body": (
            "Hi team, please prepare the project "
            "updates for our monthly review meeting."
        )
    }
]


for sample in samples:

    message = EmailMessage()

    message["From"] = sample["sender"]

    message["Reply-To"] = sample["reply_to"]

    message["To"] = "recipient@example.com"

    message["Subject"] = sample["subject"]

    message.set_content(sample["body"])

    file_path = SAMPLE_DIR / sample["filename"]

    file_path.write_bytes(
        message.as_bytes()
    )


print("\nDemo data created successfully.")

print("Historical cases:", len(df))

print("Sample EML files:", len(samples))

print("Location:", DEMO_DIR)

print("\nReview status:")

print(df["review_status"].value_counts())