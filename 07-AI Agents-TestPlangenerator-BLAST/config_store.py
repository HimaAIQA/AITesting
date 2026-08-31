import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"
ENV_PATH = BASE_DIR / ".env"

DEFAULTS = {
    "jira_url": "",
    "jira_email": "",
    "jira_api_token": "",
    "provider": "groq",
    "groq_api_key": "",
    "ollama_url": "http://localhost:11434",
    "ollama_model": "gemma3:1b",
}


def _seed_from_env() -> dict:
    seeded = {}
    if not ENV_PATH.exists():
        return seeded

    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")

        if key in {"JIRA_URL", "jira_url"}:
            seeded["jira_url"] = value
        elif key in {"JIRA_EMAIL", "jira_email"}:
            seeded["jira_email"] = value
        elif key in {"JIRA_API_TOKEN", "jira_api_token"}:
            seeded["jira_api_token"] = value
        elif key in {"GROQ_API_KEY", "groq_api_key", "Groq_TToken"} and value:
            seeded["groq_api_key"] = value
        elif key in {"OLLAMA_URL", "ollama_url"} and value:
            seeded["ollama_url"] = value
        elif key in {"OLLAMA_MODEL", "ollama_model"} and value:
            seeded["ollama_model"] = value
    return seeded


def load_config() -> dict:
    config = dict(DEFAULTS)
    config.update(_seed_from_env())
    if CONFIG_PATH.exists():
        try:
            stored = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            config.update(stored)
        except (json.JSONDecodeError, OSError):
            pass
    return config


def save_config(settings: dict) -> None:
    config = load_config()
    for key in list(config.keys()):
        if key in settings:
            config[key] = settings[key]
    CONFIG_PATH.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")


def is_configured() -> bool:
    c = load_config()
    jira_ok = bool(c["jira_url"] and c["jira_email"] and c["jira_api_token"])
    provider = c.get("provider", "groq")
    if provider == "groq":
        return jira_ok and bool(c.get("groq_api_key"))
    return jira_ok and bool(c.get("ollama_url"))


def get_jira_credentials() -> dict:
    c = load_config()
    return {
        "jira_url": c["jira_url"],
        "jira_email": c["jira_email"],
        "jira_api_token": c["jira_api_token"],
    }


def get_llm_config() -> dict:
    c = load_config()
    return {
        "provider": c.get("provider", "groq"),
        "groq_api_key": c.get("groq_api_key", ""),
        "ollama_url": c.get("ollama_url", "http://localhost:11434"),
        "ollama_model": c.get("ollama_model", "gemma3:1b"),
    }
