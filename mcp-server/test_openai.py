
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
import os

env_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(env_path)

if not os.getenv("OPENAI_API_KEY"):
    print("ERROR: API key not found. Check your root .env file.")
else:
    try:
        client = OpenAI()
        response = client.responses.create(
            model="gpt-6-luna",
            input="Say: Twiggy Genie AI connection successful!"
        )
        print(response.output_text)
    except Exception as e:
        print("API connection failed:", str(e))
