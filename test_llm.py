from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen3:8b",
    temperature=0,
)

print("Sending...")

response = llm.invoke("Say hello.")

print(response.content)