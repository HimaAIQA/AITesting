"""config_store.py — persisted settings for the Test Case Generator.

Settings (Jira credentials, provider choice, Groq key) are stored in a local
config.json next to this module, excluded from version control. On first run,
values are seeded from the sibling .env file if it exists. No credentials are
ever hardcoded in source.
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"
ENV_PATH = BASE_DIR / ".env"

DEFAULTS = {
    "jira_url": "",
    "jira_email": "",
    "jira_api_token": "",
    "provider": "ollama",          # "ollama" | "groq"
    "ollama_url": "http://localhost:11434",
    "ollama_model": "gemma3:1b",
    "groq_api_key": "",
}


def _seed_from_env() -> dict:
    """Read .env (if present) into a settings dict. Parses KEY=VALUE lines."""
    seeded = {}
    if not ENV_PATH.exists():
        return seeded
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.strip().strip('"').strip("'")
        key = key.strip()
        normalized = key.upper().replace("-", "_")

        # Jira
        if normalized in {"JIRA_URL"}:
            seeded["jira_url"] = value
        elif normalized in {"JIRA_EMAIL"}:
            seeded["jira_email"] = value
        elif normalized in {"JIRA_API_TOKEN"}:
            seeded["jira_api_token"] = value
        # Ollama
        elif normalized in {"OLLAMA_URL", "OLLAMAURL"}:
            seeded["ollama_url"] = value
        elif normalized in {"OLLAMA_MODEL", "OLLAMAMODEL"}:
            seeded["ollama_model"] = value
        # Groq (only seed when a value is actually present)
        elif normalized in {"GROQ_API_KEY", "GROQAPIKEY", "GROQ_TOKEN"} and value:
            seeded["groq_api_key"] = value
        elif normalized in {"PROVIDER"} and value:
            seeded["provider"] = value.strip().lower()
    return seeded


def load_config() -> dict:
    """Return the current settings, merged over defaults and .env seeds."""
    config = dict(DEFAULTS)
    config.update(_seed_from_env())
    if CONFIG_PATH.exists():
        try:
            stored = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            config.update(stored)
        except (json.JSONDecodeError, OSError):
            pass  # corrupt/missing config falls back to defaults + env
    return config


def save_config(settings: dict) -> None:
    """Persist settings to config.json (credentials stay out of source code)."""
    config = load_config()
    config.update({k: v for k, v in settings.items() if k in DEFAULTS})
    CONFIG_PATH.write_text(
        json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def get_jira_credentials() -> dict:
    """Return jira_url / jira_email / jira_api_token from current config."""
    c = load_config()
    return {
        "jira_url": c["jira_url"],
        "jira_email": c["jira_email"],
        "jira_api_token": c["jira_api_token"],
    }


def get_llm_config() -> dict:
    """Return provider + provider-specific settings from current config."""
    c = load_config()
    return {
        "provider": c["provider"],
        "ollama_url": c["ollama_url"],
        "ollama_model": c["ollama_model"],
        "groq_api_key": c["groq_api_key"],
    }


def is_configured() -> bool:
    """True when Jira and the selected provider have the needed values."""
    c = load_config()
    jira_ok = bool(c["jira_url"] and c["jira_email"] and c["jira_api_token"])
    if c["provider"] == "groq":
        return jira_ok and bool(c["groq_api_key"])
    return jira_ok
