"""app.py — Screen 1: ChatGPT-style chat for the Test Case Generator.

Run with:  streamlit run app.py   (from inside src/)
Flow: user types "create test cases for QA-102" → Jira key is parsed →
ticket fetched → merged into the template from Templates/ → sent to the
selected LLM (Ollama default, Groq fallback) → test cases rendered in chat.
"""

import re
from pathlib import Path

import streamlit as st

import config_store
import jira_client
import llm_client

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = BASE_DIR / "Templates" / "testcasecreator.md"

JIRA_KEY_RE = re.compile(r"\b([A-Z][A-Z0-9_]+-\d+)\b")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_template() -> str:
    if not TEMPLATE_PATH.exists():
        return "Generate functional test cases for the ticket below."
    return TEMPLATE_PATH.read_text(encoding="utf-8")


def parse_jira_key(message: str) -> str | None:
    match = JIRA_KEY_RE.search(message)
    return match.group(1) if match else None


def build_prompt(ticket: dict, template: str) -> str:
    """Merge the fetched ticket content into the template structure."""
    return f"""TICKET DETAILS
--------------
Key: {ticket['key']}
Summary: {ticket['summary']}
Status: {ticket['status']}

Description:
{ticket['description'] or '(no description)'}

Acceptance Criteria:
{ticket['acceptance_criteria'] or '(none provided)'}

--------------
TEMPLATE TO FOLLOW
--------------
{template}

--------------
Use ONLY the ticket details above. Do not assume undocumented features.
Mark any gaps as "Needs clarification"."""


def run_generation_flow(user_message: str) -> tuple[str, dict]:
    """End-to-end: parse key, fetch ticket, merge template, call LLM."""
    if not config_store.is_configured():
        raise RuntimeError(
            "Settings are incomplete. Open the Settings page and save Jira + provider details first."
        )

    ticket_key = parse_jira_key(user_message)
    if not ticket_key:
        raise ValueError(
            "No Jira ticket key found (e.g. QA-102). Ask like: "
            "'create test cases for QA-102'"
        )

    creds = config_store.get_jira_credentials()
    ticket = jira_client.fetch_ticket(
        creds["jira_url"], creds["jira_email"], creds["jira_api_token"], ticket_key
    )
    prompt = build_prompt(ticket, load_template())
    response, provider = llm_client.generate_test_cases(prompt)
    return response, {"ticket": ticket, "provider": provider}


# ---------------------------------------------------------------------------
# Chat UI
# ---------------------------------------------------------------------------

st.set_page_config(page_title="Test Case Generator", page_icon="🧪", layout="wide")

st.title("🧪 Test Case Generator")
st.caption("Chat with the QA assistant — ask it to create test cases for a Jira ticket.")

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hi! Ask me to create test cases, e.g. **'create test cases for QA-102'**.",
        }
    ]

# Render history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input
user_input = st.chat_input("e.g. create test cases for QA-102")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        try:
            with st.status("Working…", expanded=True) as status:
                status.write(f"Parsing Jira key from: {user_input}")
                response, meta = run_generation_flow(user_input)
                status.update(
                    label=f"Generated via **{meta['provider']}** for {meta['ticket']['key']}",
                    state="complete",
                )
            st.markdown(response)
            st.session_state.messages.append(
                {"role": "assistant", "content": response}
            )
        except (jira_client.JiraError, llm_client.LLMError, RuntimeError, ValueError) as exc:
            st.error(str(exc))
            st.session_state.messages.append(
                {"role": "assistant", "content": f"⚠️ {exc}"}
            )
