# Polyglot Voice

**Speak in one language. Be heard in another — eventually in your own voice.**

Polyglot Voice is an AI-powered voice translation application designed to enable multilingual communication. It captures spoken audio, converts it into text, translates the transcript into a target language, and generates speech from the translated text.

The project is being developed as a modular pipeline using speech recognition, large language models and text-to-speech technology. A key future goal is **cross-lingual voice cloning**, allowing users to hear translated speech in their own voice, with their consent.

> **Project status:** v0.1 — In development. Some features are implemented, while voice cloning, streaming and real-time conversations remain planned.

[GitHub Repository](https://github.com/UsamaAhmad577) · [LinkedIn](https://www.linkedin.com/in/usama-ahmad-4670162a0/)

---

## Why Polyglot?

Language barriers make everyday conversations difficult. Traditional translation applications often separate translated text from spoken communication or use generic synthetic voices.

Polyglot aims to make multilingual conversations more natural by combining speech recognition, AI-powered translation and speech generation in one application.

The project is also a practical exploration of voice AI engineering, including audio capture, audio formats, speech recognition, translation, text-to-speech, API integration and latency measurement.

## Features

### Implemented

- Browser-based audio recording using the MediaRecorder API.
- Microphone audio capture and WAV recording using Python.
- Speech-to-text transcription using Groq Whisper.
- Text translation using Groq's GPT-OSS-120B model.
- FastAPI backend with REST API endpoints.
- Browser-to-backend audio upload.
- Interactive frontend for recording and displaying transcription results.

### In development / planned

- Text-to-speech integration with multilingual voice support.
- Chinese, Urdu, French, English and Arabic speech generation.
- Cross-lingual voice cloning to preserve the speaker's vocal identity.
- Per-stage latency monitoring.
- Real-time two-way voice translation.
- Streaming audio processing.

## How It Works

The planned end-to-end pipeline:

```text
Microphone
    |
    v
Browser Audio Recording
    |
    v
FastAPI Backend
    |
    v
Speech-to-Text (Groq Whisper)
    |
    v
Translation (Groq GPT-OSS-120B)
    |
    v
Text-to-Speech / Voice Cloning
    |
    v
Translated Audio
    |
    v
Browser Audio Playback
```

Each stage is designed to be modular so that individual models and services can be replaced without redesigning the entire application.

## Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Backend | Python, FastAPI | REST API and application logic |
| ASGI Server | Uvicorn | Runs the FastAPI application |
| Speech-to-Text | Groq Whisper Large V3 Turbo | Converts audio into text |
| Translation | Groq GPT-OSS-120B | Translates text into the target language |
| TTS | Microsoft Edge TTS (planned/in development) | Generates synthetic speech |
| Voice Cloning | XTTS-v2 / ElevenLabs (under evaluation) | Generates speech using a reference voice |
| Frontend | HTML, CSS, JavaScript | Recording and audio playback |
| Browser Recording | MediaRecorder API | Captures microphone audio |
| Audio Processing | SoundDevice, SciPy | Records and saves WAV audio |
| Dependency Management | uv | Python environment and dependency management |
| API Testing | FastAPI Swagger UI, PowerShell | Endpoint testing and debugging |

## Speech and Language Support

The translation and speech-generation stages have different language capabilities.

| Language | Translation | Stock TTS | Voice Cloning |
|---|---|---|---|
| English | Supported | Planned / in development | Planned |
| Chinese | Supported | Planned / in development | Planned |
| Urdu | Supported | Planned / in development | Planned |
| French | Supported | Planned / in development | Planned |
| Arabic | Supported | Planned / in development | Planned |

*Language support for translation does not automatically guarantee support from every TTS or voice-cloning model. Actual voice availability and output quality must be tested.*

## Voice Cloning

One of the main goals of Polyglot is to preserve the speaker's voice when generating translated speech.

For example:

1. A user speaks in English.
2. The system transcribes the original speech.
3. The translation model converts it into Urdu.
4. A multilingual voice-cloning model generates Urdu speech using the user's reference voice.

Instead of training a model from scratch, the initial implementation will explore pretrained voice-cloning models such as:

- Coqui XTTS-v2
- ElevenLabs Voice Cloning
- Other multilingual voice-generation models

Voice cloning will only be used with the speaker's explicit consent.

## Current API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | API health check |
| `/ui` | GET | Serves the Polyglot web interface |
| `/docs` | GET | FastAPI Swagger documentation |
| `/translate` | POST | Accepts text and target language, returns translated text |
| `/transcribe` | POST | Accepts an audio file and returns its transcript |

### Example Translation Request

```json
{
  "text": "I am learning artificial intelligence.",
  "target_language": "Spanish"
}
```

### Example Translation Response

```json
{
  "translated_text": "Estoy aprendiendo inteligencia artificial.",
  "target_language": "Spanish"
}
```

## Getting Started

### Prerequisites

- Python
- uv package manager
- Git
- A Groq API key
- A modern browser with microphone access

### 1. Clone the Repository

```bash
git clone https://github.com/UsamaAhmad577/polyglot.git
cd polyglot
```

### 2. Install Dependencies

```bash
uv sync
```

If you are setting up from the current development environment and dependencies are missing, install them using:

```bash
uv add fastapi uvicorn openai python-dotenv python-multipart
uv add sounddevice scipy
```

For the planned Edge TTS integration:

```bash
uv add edge-tts
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get an API key from [Groq Console](https://console.groq.com/).

**Important:** Never commit your `.env` file or expose your API key publicly. Keep it in `.gitignore`.

### 4. Start the Application

```bash
uv run uvicorn main:app --reload
```

Open the application:

- Web interface: http://127.0.0.1:8000/ui
- API health check: http://127.0.0.1:8000/
- Swagger documentation: http://127.0.0.1:8000/docs

Allow microphone access when prompted by your browser.

## Project Structure

```text
polyglot/
│
├── main.py               # FastAPI application and API endpoints
├── index.html            # Browser-based recording and frontend
├── record_audio.py       # Microphone recording using SoundDevice
├── transcribe_audio.py   # Standalone Groq Whisper transcription
│
├── .env                  # API credentials (not committed)
├── .gitignore            # Excludes sensitive and unnecessary files
├── .python-version       # Python version configuration
├── pyproject.toml        # Project dependencies and metadata
├── uv.lock               # Dependency lock file
│
└── README.md
```

## Performance Monitoring

Latency measurement is an important part of developing a responsive voice translation system.

The planned performance monitoring will measure the execution time of each pipeline stage independently.

| Stage | Median Latency | Status |
|---|---|---|
| Speech-to-Text | TBD | Measurement pending |
| Translation | TBD | Measurement pending |
| Text-to-Speech | TBD | Measurement pending |
| **Total Pipeline** | **TBD** | Measurement pending |

Performance figures will be added after testing with actual requests. Results will depend on network conditions, audio duration, model selection and provider response times.

## Roadmap

- [x] Initialize Python project using uv.
- [x] Set up FastAPI backend.
- [x] Integrate Groq API.
- [x] Implement text translation.
- [x] Implement microphone audio recording.
- [x] Integrate Groq Whisper speech-to-text.
- [x] Build browser-based audio recording interface.
- [x] Upload browser-recorded audio to the backend.
- [ ] Integrate multilingual text-to-speech.
- [ ] Add translated audio playback to the frontend.
- [ ] Implement per-stage latency monitoring.
- [ ] Integrate cross-lingual voice cloning.
- [ ] Implement speaker consent and voice management.
- [ ] Add streaming audio processing.
- [ ] Develop real-time two-way voice translation.
- [ ] Containerize the application using Docker.
- [ ] Deploy the application.
- [ ] Explore MCP integration for exposing Polyglot capabilities as tools.

## What I Have Learned

- Building a speech-processing pipeline requires understanding audio sampling rates, channels, codecs and file formats.
- Browser audio recording with MediaRecorder produces audio formats that differ from Python-generated WAV recordings.
- FastAPI makes it possible to expose individual AI capabilities through REST endpoints.
- OpenAI-compatible SDKs can integrate with alternative model providers such as Groq.
- Speech recognition, translation and speech generation are separate stages, each with its own limitations and latency.
- Voice cloning requires a different approach from conventional text-to-speech.

## Responsible Use

Voice cloning can be misused for impersonation and deception.

Polyglot is intended for legitimate communication and accessibility purposes.

Planned safeguards include:

- Explicit consent before creating a cloned voice.
- Reference recordings supplied by the voice owner.
- Clear disclosure that generated audio is AI-produced.
- Restrictions against unauthorized impersonation.

Users should inform conversation participants when AI-powered voice translation is being used.

## License

License: To be decided.

Model and API licenses will be reviewed before distribution or commercial use.

## Author

**Usama Ahmad**

- GitHub: https://github.com/UsamaAhmad577
- LinkedIn: https://www.linkedin.com/in/usama-ahmad-4670162a0/
