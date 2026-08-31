# BLAST

## Objective
Build a lightweight Streamlit app that accepts a Jira ticket key, fetches the issue details, and generates a structured test plan using Groq as the LLM provider.

## Functional requirements
- Two-page Streamlit app
- Screen 1: chat interface for natural-language requests such as "create test plan for QA-102"
- Screen 2: settings page for Jira URL, Jira email, Jira API token, and Groq API key
- Default LLM provider: Groq
- Jira details used as source of truth: summary, description, acceptance criteria, status
- Output should be a structured QA test plan in markdown or JSON-like sections
- Secrets stored locally in config.json and never committed to source control

## Data flow
1. Parse Jira key from the chat message
2. Fetch issue via Jira REST API
3. Merge issue details into a local prompt template
4. Send to Groq chat completion API
5. Render the generated plan in the chat pane

## Constraints
- Do not hardcode credentials
- Use Groq API key from settings, not inline code
- Keep architecture simple and maintainable
- Prefer direct implementations over unnecessary abstraction
