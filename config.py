DEFAULT_PROMPT = """Analizza la trascrizione seguente e restituisci un JSON con questa struttura esatta:
{
  "summary": "Riassunto dettagliato del contenuto in italiano (5-10 righe)",
  "key_topics": ["topic1", "topic2", "topic3"],
  "action_items": ["azione1", "azione2"],
  "chapters": [
    {"title": "Titolo capitolo", "start": "00:00:00", "description": "Breve descrizione"}
  ]
}

Rispondi SOLO con il JSON, nessun testo aggiuntivo."""

NOTION_DATABASE_ID_ENV = "NOTION_DATABASE_ID"
NOTION_TOKEN_ENV = "NOTION_TOKEN"
OPENAI_API_KEY_ENV = "OPENAI_API_KEY"
GEMINI_API_KEY_ENV = "GEMINI_API_KEY"
HUGGINGFACE_TOKEN_ENV = "HUGGINGFACE_TOKEN"
APP_PASSWORD_ENV = "APP_PASSWORD"
