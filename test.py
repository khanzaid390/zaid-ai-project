from google import genai

client = genai.Client(
    api_key="YOUR_API_KEY_HERE"
)

models = client.models.list()

print("API key working!")
for model in models:
    print(model.name)
