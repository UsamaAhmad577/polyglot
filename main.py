
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from openai import OpenAI, APIStatusError
from pydantic import BaseModel

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError("GROQ_API_KEY is missing")

# Connect to Groq using the OpenAI-compatible SDK
client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

app = FastAPI(title="Polyglot API")

class TranslationRequest(BaseModel):
    text: str
    target_language: str

class TranslationResponse(BaseModel):
    translated_text: str
    target_language: str

@app.get("/")
def home():
    return {"message": "Polyglot API is running"}

@app.post("/translate", response_model=TranslationResponse)
def translate(request: TranslationRequest):

    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Text cannot be empty"
        )

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional translator. "
                        "Translate the given text into the requested "
                        "language. Return only the translated text."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        f"Target language: {request.target_language}\n"
                        f"Text: {request.text}"
                    )
                }
            ],
            temperature=0.2
        )

        translated_text = response.choices[0].message.content

        if not translated_text:
            raise HTTPException(
                status_code=502,
                detail="Translation returned an empty response"
            )

        return TranslationResponse(
            translated_text=translated_text.strip(),
            target_language=request.target_language
        )

    except HTTPException:
        raise

    except APIStatusError as e:
        print("GROQ API ERROR:", e.status_code, e.response.text)

        raise HTTPException(
            status_code=502,
            detail="Translation provider request failed"
        )

    except Exception as e:
        print("UNEXPECTED ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )