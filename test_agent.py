import json
import time

from agent import classify_email

print("===== AI SPAM RESEARCHER =====")

sender = input("\nSender: ")
reply_to = input("Reply-To: ")
subject = input("Subject: ")
body = input("Email body: ")

start_time = time.time()

try:

    result = classify_email(
        subject=subject,
        body=body,
        sender=sender,
        reply_to=reply_to
    )

    print("\n===== FINAL VERDICT =====")

    print(json.dumps(result, indent=4))

    print(
        "\nAnalysis time:",
        round(time.time() - start_time, 2),
        "seconds"
    )

except Exception as error:

    print("Classification failed:", error)