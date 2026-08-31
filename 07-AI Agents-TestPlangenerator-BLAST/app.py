import json
import re
from pathlib import Path

import streamlit as st

import config_store
import jira_client
import llm_client

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = BASE_DIR / "templates" / "testplan.md"
JIRA_KEY_RE = re.compile(r"\b([A-Z][A-Z0-9_]+-\d+)\b")


def load_template() -> str:
    if TEMPLATE_PATH.exists():
        return TEMPLATE_PATH.read_text(encoding="utf-8")
    return """You are a senior QA engineer. Generate a detailed test plan from the Jira ticket below.

Requirements:
- Use only the provided ticket details.
- Mark missing details as 'Needs clarification'.
- Return a valid JSON object with sections: jira_id, summary, objective, scope, preconditions, test_cases, risks_and_gaps, summary.
"""


def parse_jira_key(message: str) -> str | None:
    match = JIRA_KEY_RE.search(message)
    return match.group(1) if match else None


def extract_json_payload(response_text: str):
    clean = response_text.strip()
    if clean.startswith("```"):
        clean = clean.replace("```json", "").replace("```", "").strip()
    try:
        return json.loads(clean)
    except json.JSONDecodeError:
        return None


def truncate_text(value: str, max_chars: int = 3000) -> str:
    if value is None:
        return ""
    cleaned = re.sub(r"\s+", " ", str(value)).strip()
    if len(cleaned) <= max_chars:
        return cleaned
    return cleaned[: max_chars - 3].rstrip() + "..."


def build_prompt(ticket: dict, template: str) -> str:
    description = truncate_text(ticket.get('description')) or 'No description provided.'
    acceptance = truncate_text(ticket.get('acceptance_criteria')) or 'No acceptance criteria provided.'
    labels = ', '.join(ticket.get('labels', [])) or 'None'

    return f"""JIRA ISSUE DATA
----------------
Key: {ticket['key']}
Summary: {ticket['summary']}
Status: {ticket['status']}
Labels: {labels}
Issue Type: {ticket.get('issuetype', 'Unknown')}

Description:
{description}

Acceptance Criteria:
{acceptance}

----------------
PROMPT TEMPLATE
----------------
{template}

----------------
INSTRUCTIONS
----------------
Return a single valid JSON object with the exact structure described above. Do not include markdown fences or surrounding explanation. Use only the ticket details. If a value is missing, set it to 'Needs clarification'.
"""


def run_generation_flow(user_message: str) -> tuple[str, dict]:
    if not config_store.is_configured():
        raise RuntimeError(
            "Settings are incomplete. Open the Settings page and save Jira + Groq details first."
        )

    ticket_key = parse_jira_key(user_message)
    if not ticket_key:
        raise ValueError(
            "No Jira ticket key found. Try: 'create a test plan for QA-102'"
        )

    creds = config_store.get_jira_credentials()
    ticket = jira_client.fetch_ticket(
        creds["jira_url"],
        creds["jira_email"],
        creds["jira_api_token"],
        ticket_key,
    )
    prompt = build_prompt(ticket, load_template())
    response, provider = llm_client.generate_test_cases(prompt)
    structured = extract_json_payload(response)
    return response, {"ticket": ticket, "provider": provider, "structured": structured}


st.set_page_config(page_title="Test Plan Generator", page_icon="🧪", layout="wide")
st.title("🧪 Test Plan Generator")
st.caption("Generate a structured QA test plan from a Jira issue using Groq.")

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hi! Ask for a test plan, e.g. **'create a test plan for QA-102'**.",
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("e.g. create a test plan for QA-102")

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

            payload = meta.get("structured")
            if payload is not None:
                st.subheader("Structured JSON result")
                st.json(payload)
                st.download_button(
                    label="Download JSON",
                    data=json.dumps(payload, indent=2, ensure_ascii=False),
                    file_name=f"{meta['ticket']['key']}-test-plan.json",
                    mime="application/json",
                )
            else:
                st.markdown(response)
                st.download_button(
                    label="Download markdown",
                    data=response,
                    file_name=f"{meta['ticket']['key']}-test-plan.md",
                    mime="text/markdown",
                )

            st.session_state.messages.append({"role": "assistant", "content": response})
        except (jira_client.JiraError, llm_client.LLMError, RuntimeError, ValueError) as exc:
            st.error(str(exc))
            st.session_state.messages.append({"role": "assistant", "content": f"⚠️ {exc}"})
