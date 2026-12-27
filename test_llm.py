from ollama import Client

client = Client(
    host="http://localhost:11434"
)

response = client.chat(
    model="qwen2.5:3b",
    messages=[
        {
            "role": "system",
            "content": "You are an expert spam researcher."
        },
        {
            "role": "user",
            "content": (
                "Explain the difference between "
                "phishing, spam and legitimate emails."
            )
        }
    ],
    options={
        "temperature": 0
    }
)

print(response.message.content)