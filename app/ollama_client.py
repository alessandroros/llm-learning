import requests
from typing import Optional, Dict, Any

OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"

SYSTEM_PROMPT = """You are a logistics AI assistant.
Be precise, concise, and practical.
If unsure, clearly say what is missing."""

def chat_with_ollama(
    model: str,
    user_message: str,
    temperature: float = 0.2,
    system_prompt: Optional[str] = SYSTEM_PROMPT,
    format_json: bool = False,
) -> str:
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_message})

    payload: Dict[str, Any] = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": temperature
        },
    }

    # Ollama supports structured JSON mode
    if format_json:
        payload["format"] = "json"

    r = requests.post(OLLAMA_CHAT_URL, json=payload, timeout=180)
    r.raise_for_status()
    data = r.json()
    return data.get("message", {}).get("content", "").strip()