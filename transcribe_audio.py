
import os

from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError("GROQ_API_KEY is missing")

# Connect to Groq using the OpenAI-compatible SDK
client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

# Open the recorded audio file
with open("recording.wav", "rb") as audio_file:

    transcription = client.audio.transcriptions.create(
        file=audio_file,
        model="whisper-large-v3-turbo",
        response_format="json",
        temperature=0.0
    )

# Display recognized speech
print("Transcription:")
print(transcription.text)
