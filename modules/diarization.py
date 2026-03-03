import streamlit as st


def diarize(audio_path: str, segments: list) -> list:
    """
    Associa ogni segmento a uno speaker.
    Ritorna segments arricchiti con il campo 'speaker'.
    """
    try:
        from pyannote.audio import Pipeline
        import torch
    except ImportError:
        st.warning("pyannote.audio non installato. Diarization disabilitata.")
        return segments

    hf_token = st.secrets.get("HUGGINGFACE_TOKEN", "")
    if not hf_token:
        st.warning("Token HuggingFace mancante. Diarization disabilitata.")
        return segments

    pipeline = Pipeline.from_pretrained(
        "pyannote/speaker-diarization-3.1",
        use_auth_token=hf_token,
    )

    diarization = pipeline(audio_path)

    enriched = []
    for seg in segments:
        start_sec = _timestamp_to_seconds(seg["start"])
        speaker = _find_speaker(diarization, start_sec)
        enriched.append({**seg, "speaker": speaker})

    return enriched


def _find_speaker(diarization, time_sec: float) -> str:
    from pyannote.core import Segment

    point = Segment(time_sec, time_sec + 0.1)
    for segment, _, speaker in diarization.itertracks(yield_label=True):
        if segment.overlaps(point):
            return speaker
    return "UNKNOWN"


def _timestamp_to_seconds(ts: str) -> float:
    parts = ts.split(":")
    return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
