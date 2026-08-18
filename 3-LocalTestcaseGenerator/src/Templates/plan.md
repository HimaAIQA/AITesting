# Test Case Generator — Implementation Plan

Internal QA tool: take a Jira ticket, turn it into a test case draft with a local LLM (Ollama) and a hosted fallback (Groq). All application code lives under `src/`.

## 1. File Structure

```
3-LocalTestcaseGenerator/
├── requirements.txt
├── .gitignore               # excludes config.json, .env, __pycache__, venv
└── src/                     # everything below is the application
    ├── app.py               # Screen 1 — Chat (entry: streamlit run app.py)
    ├── pages/
    │   └── settings.py      # Screen 2 — Settings (Streamlit multipage)
    ├── config_store.py      # Read/write persisted settings (config.json + .env seeding)
    ├── jira_client.py       # Fetch ticket details via Jira REST API
    ├── llm_client.py        # Ollama (default) + Groq (fallback) calls
    ├── Templates/           # local /templates folder
    │   ├── testcasecreator.md  # test case template (reused)
    │   └── plan.md             # this plan
    ├── .env                 # existing secrets source (seeded into config.json)
    └── config.json          # generated at runtime (never committed)
```

## 2. The Two Screens

### Screen 1 — Chat (`src/app.py`)
- ChatGPT-style chat pane: message history rendered top to bottom.
- Text input + **Send** button.
- Detects a Jira key (regex `[A-Z]+-\d+`) in the user message:
  - Fetches ticket from Jira → merges summary/description/acceptance criteria into the template → sends to the selected LLM → renders generated test cases in the chat pane.
- Messages without a Jira key are answered directly by the LLM.
- Loads settings on every request, so provider changes apply immediately.

### Screen 2 — Settings (`src/pages/settings.py`)
- Form fields: Jira URL, Jira email, Jira API token, provider (Ollama / Groq), Groq API key.
- Save persists to `config.json` via `config_store.py`.
- Shows current saved values and connection status (Ollama reachable / Jira reachable).
- Credentials are never hardcoded — seeded once into `config.json` from `src/.env` if present.

## 3. Data Flow

```
User: "create test cases for QA-102"
        │
        ▼
src/app.py ── regex ──► JIRA KEY "QA-102"
        │
        ▼
src/jira_client.py ── GET {jira_url}/rest/api/3/issue/QA-102 ──► Jira REST API
        │                       (Basic Auth: email + API token)
        ▼
ticket dict { key, summary, description, acceptance_criteria, status }
        │
        ▼
template loaded from src/Templates/testcasecreator.md
        │
        ▼
prompt = template + ticket content merged in
        │
        ▼
src/llm_client.py ── provider? ──► Ollama  (http://localhost:11434, gemma3:1b)
        │            │               └─ unreachable / error?
        │            ▼               └──────► fallback
        │          Groq (api.groq.com, key from config) ──► Groq API
        ▼
generated test cases rendered as chat message in src/app.py
```

## 4. Module Responsibilities

| Module | Responsibility | Key functions |
|---|---|---|
| `src/config_store.py` | Persist settings, no secrets in code | `load_config()`, `save_config()`, `get_jira_credentials()`, `get_llm_config()`, `is_configured()` |
| `src/jira_client.py` | Jira REST calls | `fetch_ticket(jira_url, email, api_token, ticket_key)`, `check_connection(...)` |
| `src/llm_client.py` | Ollama default, Groq fallback | `generate_test_cases(prompt)`, `check_ollama(url, model)` |
| `src/app.py` | Chat UI + orchestration | `parse_jira_key()`, `build_prompt()`, `run_generation_flow()` |
| `src/pages/settings.py` | Settings UI | save/load via `config_store` |

## 5. Build Order

1. `requirements.txt` + `.gitignore`
2. `src/config_store.py` (no UI, testable in isolation)
3. `src/jira_client.py`
4. `src/llm_client.py`
5. `src/app.py`
6. `src/pages/settings.py`
7. Smoke test: compile all modules, seed `config.json` from `.env`, verify screens render

## 6. Dependencies (minimal)

- `streamlit` — UI
- `requests` — Jira + Groq HTTP calls

## 7. Run

```
cd src
pip install -r ../requirements.txt
streamlit run app.py
```
