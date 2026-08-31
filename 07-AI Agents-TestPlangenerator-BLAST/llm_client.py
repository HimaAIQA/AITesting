import json

import requests

from config_store import get_llm_config

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"


class LLMError(Exception):
    pass


def _call_groq(prompt: str, api_key: str) -> str:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROQ_MODEL,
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
    provider = cfg.get("provider", "groq")

    if provider == "groq":
        if not cfg.get("groq_api_key"):
            raise LLMError("Groq is selected but no API key is configured.")
        return _call_groq(prompt, cfg["groq_api_key"]), "groq"

    raise LLMError("This project is configured to use Groq as the LLM provider.")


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
