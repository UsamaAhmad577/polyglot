
import os
import time
import asyncio
import base64
import tempfile
from pathlib import Path

import edge_tts

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from openai import OpenAI, APIStatusError
from pydantic import BaseModel

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise RuntimeError("GROQ_API_KEY is missing")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1"
)

app = FastAPI(title="Polyglot API")


# -------------------------
# TTS voice configuration
# -------------------------

TTS_VOICES = {
    "chinese": "zh-CN-XiaoxiaoNeural",
    "urdu": "ur-PK-UzmaNeural"
}


# -------------------------
# Response models
# -------------------------

class TranslationRequest(BaseModel):
    text: str
    target_language: str


class TranslationResponse(BaseModel):
    translated_text: str
    target_language: str


# -------------------------
# Reusable translation function
# -------------------------

def translate_text(text: str, target_language: str) -> str:

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional translator. "
                    "Translate the given text into the requested language. "
                    "Return only the translated text. "
                    "Preserve the original meaning and tone."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Target language: {target_language}\n"
                    f"Text: {text}"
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

    return translated_text.strip()


# -------------------------
# Reusable STT function
# -------------------------

def transcribe_audio(file: UploadFile) -> str:

    file.file.seek(0)

    transcription = client.audio.transcriptions.create(
        file=(
            file.filename or "recording.webm",
            file.file
        ),
        model="whisper-large-v3-turbo",
        language="en",
        response_format="json",
        temperature=0.0
    )

    if not transcription.text:
        raise HTTPException(
            status_code=502,
            detail="Speech transcription returned empty text"
        )

    return transcription.text.strip()


# -------------------------
# Reusable TTS function
# -------------------------

async def generate_speech(text: str, voice: str, output_path: str):

    communicate = edge_tts.Communicate(
        text=text,
        voice=voice
    )

    await communicate.save(output_path)


# -------------------------
# Home endpoint
# -------------------------

@app.get("/")
def home():
    return {"message": "Polyglot API is running"}


# -------------------------
# Translation endpoint
# -------------------------

@app.post("/translate", response_model=TranslationResponse)
def translate(request: TranslationRequest):

    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Text cannot be empty"
        )

    try:
        translated_text = translate_text(
            request.text,
            request.target_language
        )

        return TranslationResponse(
            translated_text=translated_text,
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


# -------------------------
# Transcription endpoint
# -------------------------

@app.post("/transcribe")
def transcribe(file: UploadFile = File(...)):

    try:
        transcript = transcribe_audio(file)

        return {"transcript": transcript}

    except HTTPException:
        raise

    except APIStatusError as e:
        print("GROQ API ERROR:", e.status_code, e.response.text)

        raise HTTPException(
            status_code=502,
            detail="Speech transcription failed"
        )

    except Exception as e:
        print("TRANSCRIPTION ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Internal transcription error"
        )


# -------------------------
# Speech-to-speech endpoint
# -------------------------

@app.post("/speak")
def speak(
    file: UploadFile = File(...),
    target_language: str = Form(...)
):

    target_key = target_language.strip().lower()

    if target_key not in TTS_VOICES:
        raise HTTPException(
            status_code=400,
            detail="Supported languages are Chinese and Urdu"
        )

    voice = TTS_VOICES[target_key]

    timings = {}

    total_start = time.perf_counter()

    try:
        # Stage 1: Speech to Text

        stage_start = time.perf_counter()

        transcript = transcribe_audio(file)

        timings["stt"] = round(
            time.perf_counter() - stage_start, 3
        )

        # Stage 2: Translation

        stage_start = time.perf_counter()

        translated_text = translate_text(
            transcript,
            target_language
        )

        timings["translation"] = round(
            time.perf_counter() - stage_start, 3
        )

        # Stage 3: Text to Speech

        stage_start = time.perf_counter()

        with tempfile.NamedTemporaryFile(
            suffix=".mp3",
            delete=False
        ) as temp_audio:

            audio_path = temp_audio.name

        try:
            asyncio.run(
                generate_speech(
                    translated_text,
                    voice,
                    audio_path
                )
            )

            audio_bytes = Path(audio_path).read_bytes()

        finally:
            Path(audio_path).unlink(missing_ok=True)

        timings["tts"] = round(
            time.perf_counter() - stage_start, 3
        )

        timings["total"] = round(
            time.perf_counter() - total_start, 3
        )

        # Log timings for every successful request

        print("\n---------- POLYGLOT TIMINGS ----------")
        print(f"STT:         {timings['stt']} seconds")
        print(f"Translation: {timings['translation']} seconds")
        print(f"TTS:         {timings['tts']} seconds")
        print(f"Total:       {timings['total']} seconds")
        print("--------------------------------------\n")

        audio_base64 = base64.b64encode(
            audio_bytes
        ).decode("utf-8")

        return {
            "transcript": transcript,
            "translated_text": translated_text,
            "target_language": target_language,
            "timings": timings,
            "audio": audio_base64
        }

    except HTTPException:
        raise

    except APIStatusError as e:
        print("GROQ API ERROR:", e.status_code, e.response.text)

        raise HTTPException(
            status_code=502,
            detail="Speech translation provider failed"
        )

    except Exception as e:
        print("SPEAK ENDPOINT ERROR:", repr(e))

        raise HTTPException(
            status_code=500,
            detail="Speech-to-speech processing failed"
        )


# -------------------------
# Frontend endpoint
# -------------------------

@app.get("/ui")
def serve_ui():
    html_path = Path(__file__).parent / "index.html"
    return FileResponse(html_path)
