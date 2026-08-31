import json
import urllib.error
import urllib.request

import requests

from config_store import get_llm_config

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_GROQ_MODEL = "groq/compound"


class LLMError(Exception):
    pass


def _call_ollama(prompt: str, ollama_url: str, model: str) -> str:
    url = ollama_url.rstrip("/") + "/api/generate"
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, OSError, json.JSONDecodeError) as exc:
        raise LLMError(f"Ollama request failed: {exc}") from exc

    text = (data.get("response") or "").strip()
    if not text:
        raise LLMError("Ollama returned an empty response.")
    return text


def _call_groq(prompt: str, api_key: str, model: str) -> str:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You are a senior QA engineer. Respond with valid JSON only, no markdown fences, no prose outside the JSON object. Use only the provided ticket details. If a detail is missing, use the string 'Needs clarification'.",
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
    }

    try:
        resp = requests.post(GROQ_API_URL, json=payload, headers=headers, timeout=120)
    except requests.RequestException as exc:
        raise LLMError(f"Groq request failed: {exc}") from exc

    if resp.status_code == 401:
        raise LLMError("Groq authentication failed — check your Groq API key.")
    if resp.status_code >= 400:
        raise LLMError(f"Groq API error {resp.status_code}: {resp.text[:300]}")

    try:
        response_text = resp.json()["choices"][0]["message"]["content"].strip()
    except (ValueError, KeyError, IndexError) as exc:
        raise LLMError("Groq returned an unparseable response.") from exc

    if not response_text:
        raise LLMError("Groq returned an empty response.")
    return response_text


def generate_test_cases(prompt: str) -> tuple[str, str]:
    cfg = get_llm_config()
    provider = cfg.get("provider", "ollama")

    if provider == "ollama":
        if not cfg.get("ollama_url"):
            raise LLMError("Ollama is selected but no endpoint is configured.")
        model = cfg.get("ollama_model") or "llama3.1:8b"
        return _call_ollama(prompt, cfg["ollama_url"], model), "ollama"

    if provider == "groq":
        if not cfg.get("groq_api_key"):
            raise LLMError("Groq is selected but no API key is configured.")
        model = cfg.get("groq_model") or DEFAULT_GROQ_MODEL
        return _call_groq(prompt, cfg["groq_api_key"], model), "groq"

    raise LLMError(f"Unsupported provider: {provider}")


def check_ollama(ollama_url: str, model: str) -> tuple[bool, str]:
    try:
        with urllib.request.urlopen(ollama_url.rstrip("/") + "/api/tags", timeout=10) as resp:
            tags = json.loads(resp.read().decode("utf-8"))
        available = any(
            t.get("name") == model or t.get("name", "").startswith(model.split(":")[0])
            for t in tags.get("models", [])
        )
        return True, ("model found" if available else f"server up, model '{model}' not found")
    except (urllib.error.URLError, OSError, json.JSONDecodeError) as exc:
        return False, str(exc)


def check_groq(api_key: str) -> tuple[bool, str]:
    if not api_key:
        return False, "No Groq API key configured."
    try:
        resp = requests.get(
            "https://api.groq.com/openai/v1/models",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=20,
        )
    except requests.RequestException as exc:
        return False, str(exc)

    if resp.status_code == 200:
        return True, "Groq API reachable."
    if resp.status_code == 401:
        return False, "Groq authentication failed."
    return False, f"HTTP {resp.status_code}"
