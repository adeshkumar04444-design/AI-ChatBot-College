
import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

# Initialize Gemini client
client = genai.Client(api_key=api_key)

try:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Explain what a university chatbot does in two simple sentences."
    )

    print("\nGemini API Response:")
    print(response.text)

    print("\nGemini API connection successful!")

except Exception as error:
    print("\nGemini API Error:")
    print(error)
