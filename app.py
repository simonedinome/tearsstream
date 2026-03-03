import streamlit as st
import tempfile
import os
from pathlib import Path

import config
from modules.transcriber import transcribe
from modules.summarizer import summarize
from modules.google_docs import save_to_google_docs
from modules.youtube import download_audio
from modules.diarization import diarize

st.set_page_config(page_title="Transcriber", page_icon="🎙️", layout="centered")


def check_auth():
    if st.session_state.get("authenticated"):
        return True
    pwd = st.text_input("Password", type="password", placeholder="Inserisci la password")
    if pwd:
        if pwd == st.secrets.get("APP_PASSWORD", ""):
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Password errata")
    return False


if not check_auth():
    st.stop()


st.title("🎙️ Transcriber")

with st.sidebar:
    st.header("⚙️ Impostazioni")

    transcription_provider = st.selectbox(
        "Provider trascrizione",
        ["OpenAI Whisper", "Gemini 2.5 Flash"],
    )

    summary_provider = st.selectbox(
        "Provider sintesi",
        ["OpenAI GPT-4o-mini", "Gemini 2.5 Flash"],
    )

    use_diarization = st.toggle(
        "Speaker Diarization",
        value=False,
        help="Identifica chi parla in ogni segmento. Richiede più tempo.",
    )

    st.divider()

    prompt = st.text_area(
        "Prompt di sintesi",
        value=config.DEFAULT_PROMPT,
        height=200,
        help="Modifica per personalizzare l'output della sintesi",
    )

st.subheader("Input")
input_type = st.radio(
    "Tipo di input",
    ["📁 File upload", "🔗 URL (YouTube / link diretto)"],
    horizontal=True,
)

audio_path = None
original_name = None

if input_type == "📁 File upload":
    uploaded = st.file_uploader(
        "Carica file audio o video",
        type=["mp3", "mp4", "wav", "m4a", "mkv", "webm", "ogg", "flac"],
    )
    if uploaded:
        suffix = Path(uploaded.name).suffix
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
        tmp.write(uploaded.read())
        tmp.flush()
        audio_path = tmp.name
        original_name = uploaded.name
        st.success(f"File caricato: {uploaded.name}")

else:
    url = st.text_input("Incolla URL", placeholder="https://youtube.com/watch?v=...")
    if url:
        if st.button("⬇️ Scarica audio"):
            with st.spinner("Download in corso..."):
                try:
                    audio_path, original_name = download_audio(url)
                    st.session_state.audio_path = audio_path
                    st.session_state.original_name = original_name
                    st.success(f"Scaricato: {original_name}")
                except Exception as e:
                    st.error(f"Errore download: {e}")

    if "audio_path" in st.session_state and st.session_state.audio_path:
        audio_path = st.session_state.audio_path
        original_name = st.session_state.original_name

if audio_path:
    st.divider()
    if st.button("🚀 Elabora", type="primary", use_container_width=True):
        progress_bar = st.progress(0)
        status = st.empty()

        try:
            status.text("📝 Trascrizione in corso...")
            transcript, language, segments = transcribe(audio_path, transcription_provider)
            progress_bar.progress(35)

            if use_diarization:
                status.text("🎙️ Identificazione speaker in corso...")
                segments = diarize(audio_path, segments)
                progress_bar.progress(60)

            status.text("🧠 Sintesi in corso...")
            result = summarize(transcript, prompt, summary_provider)
            progress_bar.progress(80)

            status.text("📤 Salvataggio su Google Docs...")
            doc_url = save_to_google_docs(
                filename=original_name,
                transcript=transcript,
                segments=segments,
                speakers=segments if use_diarization else None,
                summary=result,
                language=language,
                transcription_provider=transcription_provider,
                summary_provider=summary_provider,
                chapters=result.get("chapters", []),
            )
            progress_bar.progress(100)
            status.empty()

            st.success("✅ Elaborazione completata!")
            st.link_button("📖 Apri su Google Docs", doc_url, use_container_width=True)

            with st.expander("🧠 Riassunto"):
                st.markdown(result.get("summary", "Nessun riassunto disponibile"))

            if result.get("key_topics"):
                with st.expander("🏷️ Argomenti chiave"):
                    st.write(", ".join(result["key_topics"]))

            if result.get("action_items"):
                with st.expander("✅ Action Items"):
                    for item in result["action_items"]:
                        st.markdown(f"- {item}")

            if result.get("chapters"):
                with st.expander("📑 Capitoli"):
                    for ch in result["chapters"]:
                        st.markdown(f"**{ch.get('start', '')}** — {ch.get('title', '')}")
                        if ch.get("description"):
                            st.caption(ch["description"])

            with st.expander("📝 Trascrizione completa"):
                for seg in segments:
                    speaker = f"[{seg['speaker']}] " if "speaker" in seg else ""
                    st.markdown(f"`{seg['start']}` {speaker}{seg['text']}")

        except Exception as e:
            st.error(f"Errore durante l'elaborazione: {e}")
            progress_bar.empty()

        finally:
            if os.path.exists(audio_path):
                os.remove(audio_path)
            if "audio_path" in st.session_state:
                del st.session_state.audio_path
                del st.session_state.original_name
