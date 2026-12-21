import time

import httpx

from app.core.config import settings


class LLMError(Exception):
    """Raised when every provider fails, so callers can fall back safely."""


def generate(prompt: str, system: str = "") -> str:
    """Try the main provider, then each fallback in order."""
    order = [settings.llm_provider.lower()]
    order += [p.strip().lower() for p in settings.llm_fallbacks.split(",") if p.strip()]

    errors, tried = [], set()
    for provider in order:
        if provider in tried:
            continue
        tried.add(provider)
        func = _PROVIDERS.get(provider)
        if func is None:
            errors.append(f"{provider}: unknown provider")
            continue
        try:
            return _call_with_retry(func, prompt, system)
        except LLMError as e:
            errors.append(f"{provider}: {e}")

    raise LLMError("All providers failed. " + " | ".join(errors))


def _call_with_retry(func, prompt: str, system: str) -> str:
    """One retry if the provider says 'too many requests' and the wait is short."""
    for attempt in range(2):
        try:
            return func(prompt, system)
        except httpx.HTTPStatusError as e:
            status = e.response.status_code
            if status == 429 and attempt == 0:
                wait = _retry_after(e.response)
                if wait <= settings.llm_max_wait:
                    time.sleep(wait)
                    continue
            raise LLMError(f"{status} {e.response.text[:200]}") from e
        except httpx.HTTPError as e:
            raise LLMError(f"request failed: {e}") from e
    raise LLMError("retries exhausted")


def _retry_after(response: httpx.Response) -> float:
    try:
        return float(response.headers.get("retry-after", "2"))
    except ValueError:
        return 2.0


def _messages(prompt: str, system: str) -> list[dict]:
    messages = []
    if system.strip():
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    return messages


def _groq(prompt: str, system: str) -> str:
    if not settings.groq_api_key:
        raise LLMError("GROQ_API_KEY is not set")
    r = httpx.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {settings.groq_api_key}"},
        json={
            "model": settings.groq_model,
            "temperature": 0.1,
            "messages": _messages(prompt, system),
        },
        timeout=settings.llm_timeout,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()


def _ollama(prompt: str, system: str) -> str:
    r = httpx.post(
        f"{settings.ollama_base_url}/api/chat",
        json={
            "model": settings.ollama_model,
            "stream": False,
            "options": {"temperature": 0.1},
            "messages": _messages(prompt, system),
        },
        timeout=settings.llm_timeout,
    )
    r.raise_for_status()
    return r.json()["message"]["content"].strip()


def _gemini(prompt: str, system: str) -> str:
    if not settings.gemini_api_key:
        raise LLMError("GEMINI_API_KEY is not set")
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.1},
    }
    if system.strip():
        body["systemInstruction"] = {"parts": [{"text": system}]}
    r = httpx.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent",
        params={"key": settings.gemini_api_key},
        json=body,
        timeout=settings.llm_timeout,
    )
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()


_PROVIDERS = {"groq": _groq, "ollama": _ollama, "gemini": _gemini}