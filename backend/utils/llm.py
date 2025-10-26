import os
from typing import Optional, Tuple
import httpx


GROQ_API_KEY = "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"
GROQ_MODEL = "groq/compound-mini"

# Accept either GOOGLE_API_KEY or GEMINI_API_KEY
GOOGLE_API_KEY = "AIzaSyB9oeBjNmubTbF8SRN590ShQZtGzl5hgCY"
GEMINI_MODEL = "gemini-2.5-flash"


async def _post_json(url: str, headers: dict | None, payload: dict, retries: int = 2, timeout: int = 60) -> Optional[dict]:
    last_error: Optional[Exception] = None
    for _ in range(retries + 1):
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                r = await client.post(url, headers=headers, json=payload)
                if r.status_code < 400:
                    return r.json()
                # capture error body for debugging
                try:
                    _ = r.json()
                except Exception:
                    _ = None
        except Exception as e:
            last_error = e
    return None


async def _groq_complete(prompt: str) -> Optional[str]:
    if not GROQ_API_KEY:
        return None
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {"model": GROQ_MODEL, "messages": [{"role": "user", "content": prompt}], "temperature": 0.2}
    data = await _post_json(url, headers, payload)
    if not data:
        return None
    try:
        text = data["choices"][0]["message"]["content"].strip()
        return text or None
    except Exception:
        return None


async def _gemini_complete(prompt: str) -> Optional[str]:
    if not GOOGLE_API_KEY:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GOOGLE_API_KEY}"
    payload = {
        "contents": [
            {"role": "user", "parts": [{"text": prompt}]}
        ],
        "generationConfig": {"temperature": 0.2}
    }
    data = await _post_json(url, None, payload)
    if not data:
        return None
    try:
        text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        return text or None
    except Exception:
        return None


async def complete_text_with_meta(prompt: str) -> Tuple[str, Optional[str]]:
    text = await _groq_complete(prompt)
    if text:
        return text, "groq"
    text = await _gemini_complete(prompt)
    if text:
        return text, "gemini"
    return "", None


async def complete_text(prompt: str) -> str:
    text, _ = await complete_text_with_meta(prompt)
    return text


async def complete_text_with_provider(prompt: str, provider: str) -> Tuple[str, Optional[str]]:
    provider_l = (provider or '').strip().lower()
    if provider_l == 'gemini':
        text = await _gemini_complete(prompt)
        if text:
            return text, 'gemini'
        text = await _groq_complete(prompt)
        return (text or ''), ('groq' if text else None)
    if provider_l == 'groq':
        text = await _groq_complete(prompt)
        if text:
            return text, 'groq'
        text = await _gemini_complete(prompt)
        return (text or ''), ('gemini' if text else None)
    return await complete_text_with_meta(prompt)


def llm_keys_present() -> dict:
    return {
        "groq": bool(GROQ_API_KEY),
        "gemini": bool(GOOGLE_API_KEY),
        "groq_model": GROQ_MODEL,
        "gemini_model": GEMINI_MODEL,
    }
