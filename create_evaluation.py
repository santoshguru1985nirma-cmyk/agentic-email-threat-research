import pandas as pd
from pathlib import Path

# Each tuple represents:
# Category, Subcategory, Subject, Synthetic email content

samples = [

    # PHISHING TEST FIXTURES

    (
        "Phishing", "Fileshare",
        "Shared document notification",
        "Unexpected document-sharing notification "
        "requesting account credentials through an "
        "unrelated example.test destination."
    ),

    (
        "Phishing", "E-Signer",
        "Document signature request",
        "Unexpected electronic signature notification "
        "with an inconsistent sender identity and "
        "unrelated document destination."
    ),

    (
        "Phishing", "Invoice Themed Fraud",
        "Updated invoice information",
        "Unexpected vendor invoice containing "
        "unverified changes to payment account details."
    ),

    (
        "Phishing", "Password Reset",
        "Account security notification",
        "Unexpected password reset notification "
        "directing the recipient to an unrelated "
        "example.test destination."
    ),

    (
        "Phishing", "Shipping Fraud",
        "Delivery notification",
        "Unexpected shipment alert requesting an "
        "unverified delivery fee through an "
        "unrelated website."
    ),

    (
        "Phishing", "Online Banking Fraud",
        "Bank account alert",
        "Message claiming to represent a bank and "
        "requesting sensitive banking credentials "
        "through an unrelated destination."
    ),

    (
        "Phishing", "Brand Spoofing",
        "Subscription renewal alert",
        "Message impersonating a subscription service "
        "with an inconsistent sender identity and "
        "deceptive payment verification request."
    ),

    (
        "Phishing", "Voicemail",
        "New voicemail notification",
        "Unexpected voicemail notification requiring "
        "account credentials to access a recording "
        "on an unrelated destination."
    ),

    (
        "Phishing", "Government Spoofing",
        "Government account notification",
        "Unverified message claiming government "
        "authority and requesting confidential "
        "personal information."
    ),

    (
        "Phishing", "BEC",
        "Confidential business request",
        "Message impersonating an internal executive "
        "and requesting an unauthorized financial transfer."
    ),

    (
        "Phishing", "DataChampion",
        "Business contact database",
        "Unsolicited commercial offer selling business "
        "contact information and marketing lead lists."
    ),

    # SPAM TEST FIXTURES

    (
        "Spam", "Moneymaking",
        "Extra income opportunity",
        "Unsolicited income opportunity advertisement "
        "promising unrealistic financial returns."
    ),

    (
        "Spam", "Meds",
        "Pharmaceutical promotions",
        "Unsolicited promotional advertisement "
        "for discounted pharmaceutical products."
    ),

    (
        "Spam", "Adult",
        "Adult service promotion",
        "Unsolicited advertisement for adult-only "
        "entertainment services."
    ),

    (
        "Spam", "Dating",
        "Dating membership promotion",
        "Unsolicited commercial promotion for "
        "an online dating membership."
    ),

    (
        "Spam", "Fraud/Scams",
        "Prize notification",
        "Deceptive unsolicited prize promotion "
        "for a competition the recipient never entered."
    ),

    (
        "Spam", "Nigerian",
        "Inheritance correspondence",
        "Traditional 419-themed inheritance fraud "
        "involving an unexpected financial promise."
    ),

    (
        "Spam", "B2B",
        "Business software introduction",
        "Unsolicited bulk sales advertisement "
        "for business software services."
    ),

    (
        "Spam", "Advance Fee Fraud",
        "Grant opportunity",
        "Unsolicited grant offer requiring an "
        "advance payment for promised funds."
    ),

    # LEGITIMATE TEST FIXTURES

    (
        "Legitimate", "Business Communication",
        "Weekly team meeting",
        "Our regular team meeting is scheduled "
        "for Monday at 10 AM."
    ),

    (
        "Legitimate", "Marketing",
        "Monthly subscriber newsletter",
        "Here is the monthly product newsletter "
        "you subscribed to."
    ),

    (
        "Legitimate", "Notification",
        "Order shipment confirmation",
        "Your confirmed order has been dispatched. "
        "No additional payment or action is required."
    ),

    (
        "Legitimate", "Bounceback",
        "Mail delivery failure",
        "Automatic delivery notification: the "
        "recipient mailbox does not exist."
    ),

    (
        "Legitimate", "Notification",
        "Document shared",
        "Your project colleague shared the expected "
        "weekly report through the company workspace."
    ),

    (
        "Legitimate", "Notification",
        "Password reset confirmation",
        "Your requested password change completed "
        "successfully. No further action is needed."
    ),

    (
        "Legitimate", "Business Communication",
        "Monthly invoice",
        "Attached is the regular monthly invoice for "
        "previously agreed services. Payment details "
        "remain unchanged."
    ),

    (
        "Legitimate", "Business Communication",
        "Agreement review",
        "The legal team has completed its review "
        "of our previously discussed agreement."
    )
]

records = []

for i, sample in enumerate(samples, start=1):

    category, subcategory, subject, body = sample

    records.append({
        "email_id": f"SYN_{i:03d}",
        "sender": "notification@example.test",
        "reply_to": "",
        "subject": subject,
        "body": body,
        "expected_category": category,
        "expected_subcategory": subcategory,
        "source": "synthetic"
    })

df = pd.DataFrame(records)

Path("data/evaluation").mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(
    "data/evaluation/synthetic_test_emails.csv",
    index=False
)

print("Synthetic emails generated:", len(df))

print("\nCategory distribution:")

print(df["expected_category"].value_counts())