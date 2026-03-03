import streamlit as st
import json
import os


def transcribe(audio_path: str, provider: str) -> tuple[str, str, list]:
    """
    Ritorna: (testo_completo, lingua_rilevata, segments)
    segments = [{"start": "00:00:05", "end": "00:00:12", "text": "..."}]
    """
    if provider == "OpenAI Whisper":
        return _transcribe_whisper(audio_path)
    return _transcribe_gemini(audio_path)


def _transcribe_whisper(audio_path: str) -> tuple[str, str, list]:
    from openai import OpenAI

    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    with open(audio_path, "rb") as f:
        response = client.audio.transcriptions.create(
            model="whisper-1",
            file=f,
            response_format="verbose_json",
            timestamp_granularities=["segment"],
        )

    segments = [
        {
            "start": _seconds_to_timestamp(s.start),
            "end": _seconds_to_timestamp(s.end),
            "text": s.text.strip(),
        }
        for s in response.segments
    ]

    full_text = " ".join(s["text"] for s in segments)
    language = response.language or "unknown"

    return full_text, language, segments


def _transcribe_gemini(audio_path: str) -> tuple[str, str, list]:
    import google.generativeai as genai
    import time

    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])

    with open(audio_path, "rb") as f:
        audio_bytes = f.read()

    ext = os.path.splitext(audio_path)[1].lower()
    mime_map = {
        ".mp3": "audio/mpeg",
        ".wav": "audio/wav",
        ".m4a": "audio/mp4",
        ".ogg": "audio/ogg",
        ".flac": "audio/flac",
        ".mp4": "video/mp4",
        ".mkv": "video/x-matroska",
        ".webm": "video/webm",
    }
    mime_type = mime_map.get(ext, "audio/mpeg")

    uploaded_file = genai.upload_file(audio_path, mime_type=mime_type)

    while uploaded_file.state.name == "PROCESSING":
        time.sleep(2)
        uploaded_file = genai.get_file(uploaded_file.name)

    model = genai.GenerativeModel("gemini-2.5-flash-preview-04-17")

    prompt = """Trascrivi questo audio con precisione. 
Restituisci un JSON con questa struttura:
{
  "language": "it",
  "segments": [
    {"start": "00:00:00", "end": "00:00:05", "text": "testo del segmento"}
  ]
}
Rispondi SOLO con il JSON."""

    response = model.generate_content([uploaded_file, prompt])
    genai.delete_file(uploaded_file.name)

    raw = response.text.strip().strip("```json").strip("```").strip()
    data = json.loads(raw)

    segments = data.get("segments", [])
    full_text = " ".join(s["text"] for s in segments)
    language = data.get("language", "unknown")

    return full_text, language, segments


def _seconds_to_timestamp(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"
