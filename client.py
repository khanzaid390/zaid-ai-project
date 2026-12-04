from google import genai

client = genai.Client(
    api_key="YOUR_API_KEY_HERE"
)

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config={
        "system_instruction": "You are Jarvis, a helpful assistant."
    }
)

response = chat.send_message("What is coding?")

print(response.text)

