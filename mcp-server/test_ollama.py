
import ollama

response = ollama.chat(
    model="qwen2.5:3b",
    messages=[
        {
            "role": "user",
            "content": "You are Twiggy Genie, a friendly food ordering assistant. Introduce yourself."
        }
    ]
)

print(response["message"]["content"])
