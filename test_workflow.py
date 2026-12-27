import json

from agent_workflow import run_investigation


result = run_investigation(
    subject="Updated team meeting schedule",
    sender="colleague@example.com",
    reply_to="colleague@example.com",
    body=(
        "Hi team, our weekly meeting has been "
        "rescheduled to Thursday at 10 AM."
    )
)


print("\n===== LANGGRAPH WORKFLOW =====")

for step in result["trace"]:
    print("Executed:", step)


print("\n===== WORKFLOW STATUS =====")
print(result["status"])


print("\n===== CLASSIFICATION ATTEMPTS =====")
print(result["attempts"])


print("\n===== FINAL VERDICT =====")

if result["status"] == "completed":

    print(
        json.dumps(
            result["verdict"],
            indent=4
        )
    )

else:

    print(result["error"])