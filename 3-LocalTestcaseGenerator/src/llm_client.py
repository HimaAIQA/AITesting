"""llm_client.py — generate test cases via Ollama (default) or Groq (fallback).

Provider rules (per prompt.md):
- Default provider is Ollama (local server, gemma3:1b).
- Groq is used only when Ollama is unavailable OR the user explicitly
  selected Groq in Settings.
- The Groq API key always comes from config_store — never hardcoded.
"""

import json
import urllib.error
import urllib.request

import requests

from config_store import get_llm_config

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"


class LLMError(Exception):
    """Raised when no provider could produce a response."""


def _call_ollama(prompt: str, ollama_url: str, model: str) -> str:
    """Call the local Ollama server's generate endpoint (streaming=False)."""
    url = ollama_url.rstrip("/") + "/api/generate"
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode(
        "utf-8"
    )
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, OSError, json.JSONDecodeError) as exc:
        raise LLMError(f"Ollama request failed: {exc}") from exc
    text = (data.get("response") or "").strip()
    if not text:
        raise LLMError("Ollama returned an empty response.")
    return text


def _call_groq(prompt: str, api_key: str) -> str:
    """Call Groq's OpenAI-compatible chat completions endpoint."""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3,
    }
    try:
        resp = requests.post(
            GROQ_API_URL, json=payload, headers=headers, timeout=120
        )
    except requests.RequestException as exc:
        raise LLMError(f"Groq request failed: {exc}") from exc
    if resp.status_code == 401:
        raise LLMError("Groq authentication failed — check your Groq API key.")
    if resp.status_code >= 400:
        raise LLMError(f"Groq API error {resp.status_code}: {resp.text[:300]}")
    try:
        text = resp.json()["choices"][0]["message"]["content"].strip()
    except (ValueError, KeyError, IndexError) as exc:
        raise LLMError("Groq returned an unparseable response.") from exc
    if not text:
        raise LLMError("Groq returned an empty response.")
    return text


def generate_test_cases(prompt: str) -> tuple[str, str]:
    """Generate test cases from the prompt using the configured provider.

    Returns (response_text, provider_used). Falls back from Ollama to Groq
    when Ollama fails and a Groq key is available.
    """
    cfg = get_llm_config()
    provider = cfg["provider"]
    fallback_error = None

    if provider == "ollama":
        try:
            return _call_ollama(prompt, cfg["ollama_url"], cfg["ollama_model"]), "ollama"
        except LLMError as exc:
            fallback_error = str(exc)
            if not cfg["groq_api_key"]:
                raise LLMError(
                    f"{fallback_error} — and no Groq key is configured to fall back to."
                ) from exc

    # provider == "groq", or Ollama failed and a Groq key exists
    if not cfg["groq_api_key"]:
        raise LLMError("Groq is selected but no API key is configured.")
    try:
        return _call_groq(prompt, cfg["groq_api_key"]), "groq"
    except LLMError as exc:
        if provider == "groq":
            raise
        raise LLMError(
            f"Ollama failed ({fallback_error}); Groq fallback also failed: {exc}"
        ) from exc


def check_ollama(ollama_url: str, model: str) -> tuple[bool, str]:
    """Reachability check for the Settings screen."""
    try:
        with urllib.request.urlopen(
            ollama_url.rstrip("/") + "/api/tags", timeout=10
        ) as resp:
            tags = json.loads(resp.read().decode("utf-8"))
        available = any(
            t.get("name") == model or t.get("name", "").startswith(model.split(":")[0])
            for t in tags.get("models", [])
        )
        return True, ("model found" if available else f"server up, model '{model}' not found")
    except (urllib.error.URLError, OSError, json.JSONDecodeError) as exc:
        return False, str(exc)
