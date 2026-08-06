from ollama import chat

print("Sending...")

response = chat(
    model="qwen3:8b",
    messages=[
        {
            "role": "user",
            "content": "Say hello in one sentence."
        }
    ]
)

print(response["message"]["content"])