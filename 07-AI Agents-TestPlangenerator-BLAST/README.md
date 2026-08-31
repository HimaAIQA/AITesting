# Test Plan Generator

This project is a lightweight Streamlit app that turns a Jira ticket key into a structured QA test plan using an LLM backend. The primary implementation uses Groq and also supports a local Ollama fallback when needed.

## Features

- Chat-first workflow for issue-based test plan generation
- Jira REST API integration for fetching issue details
- Groq API integration for generation
- Local Ollama fallback for offline or restricted-provider environments
- Provider/model configuration through the app settings page
- Structured JSON response with optional download/export support
- Local config persistence in `config.json` (excluded from source control)
- Generated QA artifacts such as KAN-3 markdown and JSON test plans

## Project structure

- `app.py` — main chat screen
- `pages/settings.py` — settings page
- `config_store.py` — local config handling
- `jira_client.py` — Jira API client
- `llm_client.py` — Groq/Ollama generation client with fallback logic
- `groqconnection.py` — connectivity check for Groq models and access validation
- `templates/testplan.md` — prompt template for structured QA output
- `KAN-3-test-plan.md` — sample generated markdown test plan
- `KAN-3-test-plan.json` — sample generated JSON test plan
- `.env.example` — example environment variables
- `requirements.txt` — Python dependencies

## Run locally

1. Open a terminal in the project folder.
2. Install dependencies if needed:

   ```bash
   pip install -r requirements.txt
   ```

3. Add Jira and AI settings either:
   - in the Streamlit Settings page, or
   - by creating a `.env` file using `.env.example` as a template

4. Start the app with the working Python environment on this machine:

   ```bash
   "C:\tcgvenv\Scripts\python.exe" -m streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8502
   ```

5. Open the app in the browser at:

   ```text
   http://127.0.0.1:8502/
   ```

6. Send a message such as:

   ```text
   create a test plan for QA-102
   ```

## Provider configuration

The app supports two LLM providers:

- Groq: uses a valid Groq model such as `groq/compound`
- Ollama: uses a local model tag such as `llama3.1:8b`

The app was updated to keep Groq and Ollama models separate and to gracefully fall back to Ollama if the chosen Groq model is unavailable or unauthorized for the current API key.

## Settings

The app stores local credentials in `config.json`, which is ignored by Git. This keeps secrets out of the repository.

## Expected behavior

The app will:
- parse the Jira ticket key from the chat input,
- fetch the issue details from Jira,
- merge the issue contents into the generation prompt,
- call the configured LLM provider to create a QA test plan,
- display the structured output in the chat, and
- allow JSON export for downstream QA work.

## Notes

- This project is intentionally simple and focused on internal QA automation.
- Groq is the preferred backend, but local Ollama is supported as a reliable fallback.
- The app was updated to avoid the earlier model mismatch problem by validating the actual Groq model access for the active key.
- Sample generated artifacts are included in the project for KAN-3 and similar test plan scenarios.
