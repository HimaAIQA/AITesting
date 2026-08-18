# AITesterBluePrint4x

An internal QA productivity tool that turns a single Jira ticket into a test case draft, using a small local LLM (Ollama) with a hosted fallback (Groq). Built with Streamlit — minimal setup, no unnecessary abstraction.

## Project Layout

- `3-LocalTestcaseGenerator/` — the Streamlit application
  - `src/app.py` — Screen 1: ChatGPT-style chat. Type e.g. `create test cases for QA-102`, the Jira key is parsed, the ticket is fetched, and test cases are generated in the chat pane.
  - `src/pages/settings.py` — Screen 2: configuration for Jira credentials, provider choice, and Groq API key, plus connection status checks.
  - `src/config_store.py` — reads/writes persisted settings (JSON config, seeded from `.env`). Credentials are never hardcoded.
  - `src/jira_client.py` — fetches ticket details (summary, description, acceptance criteria, status) via the Jira REST API v3.
  - `src/llm_client.py` — calls Ollama (default) or Groq (fallback), with automatic fallback logic.
  - `Templates/testcasecreator.md` — sample test case template merged with ticket content before generation.
  - `requirements.txt` — Python dependencies.
- `AntiHallucinationsFile.md` — QA assistant rules: generate output only from verified input, never invent features, mark gaps as "Needs clarification".

## How It Works

1. User types a natural-language request containing a Jira ticket key (e.g. `QA-102`).
2. The app parses the key and fetches the ticket via the Jira REST API using stored credentials.
3. The ticket content (summary, description, acceptance criteria) is merged into the template from `3-LocalTestcaseGenerator/Templates/`.
4. The combined prompt is sent to **Ollama** (default, `gemma3:1b` at `http://localhost:11434`). If Ollama is unavailable and a Groq API key is saved, the app automatically falls back to **Groq** (`llama-3.3-70b-versatile`).
5. The generated test cases are rendered back in the chat pane.

## Getting Started

1. Install dependencies:

   ```bash
   pip install -r 3-LocalTestcaseGenerator/requirements.txt
   ```

2. Ensure Ollama is running locally (default `http://localhost:11434`, model `gemma3:1b`).

3. Run the app:

   ```bash
   cd 3-LocalTestcaseGenerator/src
   streamlit run app.py
   ```

4. Open the **Settings** page and save your Jira URL, email, API token, and (optional) Groq API key. Credentials are persisted to a local `config.json` (excluded from version control) and can also be seeded via `.env`.

## Security

- No credentials are hardcoded — all secrets are stored in local config excluded from version control (`.gitignore` covers `config.json` and `.env`).
- Groq is only called when Ollama is unavailable or explicitly selected.

## License

To be determined.
