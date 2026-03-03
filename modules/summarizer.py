import streamlit as st
import json


def summarize(transcript: str, prompt: str, provider: str) -> dict:
    """
    Ritorna un dict con: summary, key_topics, action_items, chapters
    """
    full_prompt = f"{prompt}\n\nTRASCRIZIONE:\n{transcript}"

    if provider == "OpenAI GPT-4o-mini":
        return _summarize_openai(full_prompt)
    return _summarize_gemini(full_prompt)


def _summarize_openai(prompt: str) -> dict:
    from openai import OpenAI

    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.3,
    )

    return _parse_response(response.choices[0].message.content)


def _summarize_gemini(prompt: str) -> dict:
    import google.generativeai as genai

    genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
    model = genai.GenerativeModel("gemini-2.5-flash-preview-04-17")

    response = model.generate_content(prompt)
    raw = response.text.strip().strip("```json").strip("```").strip()

    return _parse_response(raw)


def _parse_response(raw: str) -> dict:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "summary": raw,
            "key_topics": [],
            "action_items": [],
            "chapters": [],
        }
