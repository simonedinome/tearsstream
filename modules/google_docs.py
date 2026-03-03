import streamlit as st
import json
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build


SCOPES = [
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/drive.file",
]


def _get_credentials():
    service_account_info = json.loads(st.secrets["GOOGLE_SERVICE_ACCOUNT_JSON"])
    return service_account.Credentials.from_service_account_info(
        service_account_info, scopes=SCOPES
    )


def save_to_google_docs(
    filename: str,
    transcript: str,
    segments: list,
    speakers: list | None,
    summary: dict,
    language: str,
    transcription_provider: str,
    summary_provider: str,
    chapters: list,
) -> str:
    creds = _get_credentials()
    docs_service = build("docs", "v1", credentials=creds)
    drive_service = build("drive", "v3", credentials=creds)

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    title = f"{filename} — {now}"

    doc = docs_service.documents().create(body={"title": title}).execute()
    doc_id = doc["documentId"]

    folder_id = st.secrets.get("GOOGLE_DRIVE_FOLDER_ID", "")
    if folder_id:
        drive_service.files().update(
            fileId=doc_id,
            addParents=folder_id,
            removeParents="root",
            fields="id, parents",
        ).execute()

    requests = _build_requests(
        language=language,
        transcription_provider=transcription_provider,
        summary_provider=summary_provider,
        summary=summary,
        chapters=chapters,
        segments=speakers if speakers else segments,
        use_diarization=speakers is not None,
    )

    docs_service.documents().batchUpdate(
        documentId=doc_id,
        body={"requests": requests},
    ).execute()

    return f"https://docs.google.com/document/d/{doc_id}/edit"


def _build_requests(
    language: str,
    transcription_provider: str,
    summary_provider: str,
    summary: dict,
    chapters: list,
    segments: list,
    use_diarization: bool,
) -> list:
    requests = []
    cursor = 1

    def insert(text: str, style: str = "NORMAL_TEXT") -> None:
        nonlocal cursor
        requests.append({
            "insertText": {
                "location": {"index": cursor},
                "text": text,
            }
        })
        if style != "NORMAL_TEXT":
            requests.append({
                "updateParagraphStyle": {
                    "range": {"startIndex": cursor, "endIndex": cursor + len(text)},
                    "paragraphStyle": {"namedStyleType": style},
                    "fields": "namedStyleType",
                }
            })
        cursor += len(text)

    insert("📋 Metadati\n", "HEADING_2")
    insert(f"Lingua rilevata: {language}\n")
    insert(f"Trascrizione: {transcription_provider}\n")
    insert(f"Sintesi: {summary_provider}\n\n")

    if summary.get("summary"):
        insert("🧠 Riassunto\n", "HEADING_2")
        insert(f"{summary['summary']}\n\n")

    if summary.get("key_topics"):
        insert("🏷️ Argomenti chiave\n", "HEADING_2")
        insert(", ".join(summary["key_topics"]) + "\n\n")

    if summary.get("action_items"):
        insert("✅ Action Items\n", "HEADING_2")
        for item in summary["action_items"]:
            insert(f"• {item}\n")
        insert("\n")

    if chapters:
        insert("📑 Capitoli\n", "HEADING_2")
        for ch in chapters:
            insert(f"{ch.get('start', '')} — {ch.get('title', '')}\n", "HEADING_3")
            if ch.get("description"):
                insert(f"{ch['description']}\n")
        insert("\n")

    insert("📝 Trascrizione completa\n", "HEADING_2")
    for seg in segments:
        speaker_prefix = f"[{seg['speaker']}] " if "speaker" in seg else ""
        line = f"{seg['start']}  {speaker_prefix}{seg['text']}\n"
        insert(line)

    return requests
