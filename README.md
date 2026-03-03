# 🎙️ Transcriber

App Streamlit per trascrivere audio/video automaticamente con sintesi AI e salvataggio su Notion.

## Setup

### 1. Google Cloud — Service Account

1. Vai su https://console.cloud.google.com
2. Crea un nuovo progetto (o usa uno esistente)
3. Vai su **APIs & Services → Library** → abilita:
   - **Google Docs API**
   - **Google Drive API**
4. Vai su **APIs & Services → Credentials → Create Credentials → Service Account**
5. Dai un nome, clicca **Create and Continue** → **Done**
6. Clicca sul service account appena creato → tab **Keys** → **Add Key → JSON**
7. Scarica il file `.json` — contiene le credenziali

### 2. Cartella Google Drive

1. Crea una cartella su Google Drive (es. "Trascrizioni")
2. Aprila nel browser e copia l'ID dall'URL: `drive.google.com/drive/folders/{FOLDER_ID}`
3. Clicca destro sulla cartella → **Condividi** → incolla l'email del service account (la trovi nel JSON come `client_email`) → **Editor**

### 3. Configurazione secrets

Copia il template:
```bash
cp .streamlit/secrets.toml.template .streamlit/secrets.toml
```

Compila `secrets.toml`: incolla l'intero contenuto del file JSON scaricato nel campo `GOOGLE_SERVICE_ACCOUNT_JSON`, e il folder ID nel campo `GOOGLE_DRIVE_FOLDER_ID`.

### 4. Deploy su Streamlit Community Cloud

1. Pusha il repo su GitHub (pubblico)
2. Vai su https://share.streamlit.io
3. Collega il repo → seleziona `app.py`
4. Vai su **Settings → Secrets** → incolla il contenuto del tuo `secrets.toml`
5. Deploy

### 5. Speaker Diarization (opzionale)

Richiede:
- Account su https://huggingface.co (gratuito)
- Accettare i termini del modello: https://huggingface.co/pyannote/speaker-diarization-3.1
- Generare un token su https://huggingface.co/settings/tokens
- Incollare il token in `HUGGINGFACE_TOKEN` nei secrets

> ⚠️ La diarization è lenta su CPU (2-5 min per file). Attivala solo quando necessario.

## Provider supportati

| Feature | Provider |
|---|---|
| Trascrizione | OpenAI Whisper API, Gemini 2.5 Flash |
| Sintesi | OpenAI GPT-4o-mini, Gemini 2.5 Flash |

## Formati supportati

Audio: mp3, wav, m4a, ogg, flac  
Video: mp4, mkv, webm  
URL: YouTube e qualsiasi sito supportato da yt-dlp
