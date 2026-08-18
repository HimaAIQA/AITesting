"""pages/settings.py — Screen 2: configuration screen.

Persists Jira credentials, provider choice and Groq API key via
config_store (JSON file). Secrets are never hardcoded in source.
"""

import streamlit as st

import config_store
import jira_client
import llm_client

st.set_page_config(page_title="Settings — Test Case Generator", page_icon="⚙️")

st.title("⚙️ Settings")
st.caption("Credentials are stored in a local config.json, excluded from version control.")

config = config_store.load_config()

with st.form("settings_form"):
    st.subheader("Jira")
    jira_url = st.text_input(
        "Jira URL",
        value=config["jira_url"],
        placeholder="https://your.atlassian.net/",
    )
    jira_email = st.text_input("Jira email ID", value=config["jira_email"])
    jira_api_token = st.text_input(
        "Jira API token",
        value=config["jira_api_token"],
        type="password",
        help="https://id.atlassian.com/manage-profile/security/api-tokens",
    )

    st.subheader("LLM Provider")
    provider = st.radio(
        "Provider",
        options=["ollama", "groq"],
        index=0 if config["provider"] == "ollama" else 1,
        format_func=lambda p: (
            "Ollama (local, default)" if p == "ollama" else "Groq (cloud, fallback)"
        ),
    )
    ollama_url = st.text_input("Ollama URL", value=config["ollama_url"])
    ollama_model = st.text_input("Ollama model", value=config["ollama_model"])
    groq_api_key = st.text_input(
        "Groq API key",
        value=config["groq_api_key"],
        type="password",
        help="https://console.groq.com/keys",
    )

    submitted = st.form_submit_button("💾 Save settings")

if submitted:
    config_store.save_config(
        {
            "jira_url": jira_url.strip(),
            "jira_email": jira_email.strip(),
            "jira_api_token": jira_api_token.strip(),
            "provider": provider,
            "ollama_url": ollama_url.strip(),
            "ollama_model": ollama_model.strip(),
            "groq_api_key": groq_api_key.strip(),
        }
    )
    st.success("Settings saved to config.json.")

st.divider()

# Connection status checks (read current saved values)
st.subheader("Connection status")
current = config_store.load_config()
col1, col2 = st.columns(2)

with col1:
    if current["jira_url"] and current["jira_email"] and current["jira_api_token"]:
        ok, err = jira_client.check_connection(
            current["jira_url"], current["jira_email"], current["jira_api_token"]
        )
        if ok:
            st.success(f"Jira reachable: {current['jira_url']}")
        else:
            st.error(f"Jira check failed: {err}")
    else:
        st.warning("Jira not configured yet.")

with col2:
    ok, detail = llm_client.check_ollama(current["ollama_url"], current["ollama_model"])
    if ok:
        st.success(f"Ollama reachable — {detail}.")
    else:
        st.error(f"Ollama unreachable: {detail}")
    if current["provider"] == "groq":
        if current["groq_api_key"]:
            st.info("Groq selected with API key saved.")
        else:
            st.warning("Groq selected but no API key saved.")

st.divider()
st.caption(
    "Provider behavior: **Ollama** is used by default. If it is unreachable and a Groq "
    "API key is saved, the app automatically falls back to **Groq**."
)
