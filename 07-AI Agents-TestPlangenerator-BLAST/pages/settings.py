import streamlit as st

import config_store
import jira_client
import llm_client

st.set_page_config(page_title="Settings — Test Plan Generator", page_icon="⚙️")

st.title("⚙️ Settings")
st.caption("Store Jira credentials and the Groq API key locally in config.json.")

config = config_store.load_config()

with st.form("settings_form"):
    st.subheader("Jira")
    jira_url = st.text_input(
        "Jira URL",
        value=config["jira_url"],
        placeholder="https://your-company.atlassian.net",
    )
    jira_email = st.text_input("Jira email ID", value=config["jira_email"])
    jira_api_token = st.text_input(
        "Jira API token",
        value=config["jira_api_token"],
        type="password",
    )

    st.subheader("LLM")
    provider = st.radio(
        "Provider",
        options=["groq", "ollama"],
        index=0 if config.get("provider", "groq") == "groq" else 1,
        format_func=lambda p: "Groq (default)" if p == "groq" else "Ollama",
    )
    groq_api_key = st.text_input(
        "Groq API key",
        value=config.get("groq_api_key", ""),
        type="password",
        help="https://console.groq.com/keys",
    )
    ollama_url = st.text_input("Ollama URL", value=config.get("ollama_url", "http://localhost:11434"))
    ollama_model = st.text_input("Ollama model", value=config.get("ollama_model", "gemma3:1b"))

    submitted = st.form_submit_button("💾 Save settings")

if submitted:
    config_store.save_config(
        {
            "jira_url": jira_url.strip(),
            "jira_email": jira_email.strip(),
            "jira_api_token": jira_api_token.strip(),
            "provider": provider,
            "groq_api_key": groq_api_key.strip(),
            "ollama_url": ollama_url.strip(),
            "ollama_model": ollama_model.strip(),
        }
    )
    st.success("Settings saved locally.")

st.divider()
st.subheader("Connection status")
current = config_store.load_config()

col1, col2 = st.columns(2)
with col1:
    if current["jira_url"] and current["jira_email"] and current["jira_api_token"]:
        ok, err = jira_client.check_connection(
            current["jira_url"],
            current["jira_email"],
            current["jira_api_token"],
        )
        if ok:
            st.success(f"Jira reachable: {current['jira_url']}")
        else:
            st.error(f"Jira check failed: {err}")
    else:
        st.warning("Jira not configured yet.")

with col2:
    if current.get("provider", "groq") == "groq":
        ok, detail = llm_client.check_groq(current.get("groq_api_key", ""))
        if ok:
            st.success(detail)
        else:
            st.error(detail)
    else:
        st.info(f"Ollama selected: {current.get('ollama_url', 'http://localhost:11434')}")

st.caption("The app uses Groq by default. Ollama can still be selected, but this project is configured for Groq-first generation.")
