# Test Plan Generator

This project is a lightweight Streamlit app that turns a Jira ticket key into a structured QA test plan using Groq as the LLM provider.

## Features

- Chat-first workflow for issue-based test plan generation
- Jira REST API integration for fetching issue details
- Groq API integration for generation
- Local settings page for Jira credentials and API keys
- Structured JSON response with optional download export
- Local config persistence in `config.json` (excluded from source control)

## Project structure

- `app.py` — main chat screen
- `pages/settings.py` — settings page
- `config_store.py` — local config handling
- `jira_client.py` — Jira API client
- `llm_client.py` — Groq generation client
- `templates/testplan.md` — template for the generation prompt
- `.env.example` — example environment variables
- `requirements.txt` — Python dependencies

## Run locally

1. Create a virtual environment if needed.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Add your Jira and Groq settings, either:
   - via the Settings page in the Streamlit app, or
   - by creating a `.env` file using `.env.example` as a template

4. Start the app:

   ```bash
   streamlit run app.py
   ```

5. Open the app in the browser and send a message such as:

   ```text
   create a test plan for QA-102
   ```

## Settings

The app stores local credentials in `config.json`, which is ignored by Git. This keeps secrets out of the repository.

## Expected behavior

The app will:
- parse the Jira ticket key from the chat input,
- fetch the issue details from Jira,
- merge the issue contents into the generation prompt,
- call Groq to create a QA test plan,
- display the structured output in the chat, with JSON export support.

## Notes

- This project is intentionally simple and focused on internal QA automation.
- Groq is the default LLM backend for this implementation.
- Ollama remains available as a selectable option in settings, but the app is configured for Groq-first generation.
