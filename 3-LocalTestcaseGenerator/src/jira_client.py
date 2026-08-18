"""jira_client.py — fetch ticket details from the Jira REST API.

Uses the cloud API v3 endpoint (also works against Server). Authentication
is Basic Auth with the email + API token pair from the settings store.
"""

from typing import Optional

import requests

_API_V3 = "/rest/api/3/issue/"
_FIELDS = "summary,description,status,customfield_10020,acceptance"


class JiraError(Exception):
    """Raised when Jira cannot be reached or the ticket cannot be fetched."""


def _extract_text(field_value) -> str:
    """Jira returns rich text as [{type, content:[...]}] — flatten to plain text."""
    if not field_value:
        return ""
    if isinstance(field_value, str):
        return field_value
    parts = []

    def walk(node):
        if isinstance(node, dict):
            text = node.get("text")
            if text:
                parts.append(text)
            for child in node.get("content", []):
                walk(child)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(field_value)
    return "\n".join(parts).strip()


def _extract_acceptance_criteria(issue: dict) -> str:
    """Look for acceptance criteria across common field ids/names."""
    fields = issue.get("fields", {})
    for key in ("customfield_10020", "acceptance"):
        value = _extract_text(fields.get(key))
        if value:
            return value
    return ""


def fetch_ticket(
    jira_url: str, email: str, api_token: str, ticket_key: str
) -> dict:
    """Fetch ticket details from Jira.

    Returns a dict with key, summary, description, acceptance_criteria, status.
    Raises JiraError on connection or API problems.
    """
    if not (jira_url and email and api_token):
        raise JiraError("Jira is not configured. Open the Settings page first.")

    base = jira_url.rstrip("/")
    url = f"{base}{_API_V3}{ticket_key}"
    params = {"fields": _FIELDS}
    auth = (email, api_token)
    headers = {"Accept": "application/json"}

    try:
        resp = requests.get(url, params=params, auth=auth, headers=headers, timeout=30)
    except requests.RequestException as exc:
        raise JiraError(f"Could not reach Jira at {base}: {exc}") from exc

    if resp.status_code == 404:
        raise JiraError(f"Ticket {ticket_key} not found on the Jira instance.")
    if resp.status_code == 401:
        raise JiraError("Jira authentication failed — check email and API token.")
    if resp.status_code == 403:
        raise JiraError("Jira access denied for this account / ticket.")
    if resp.status_code >= 400:
        raise JiraError(f"Jira API error {resp.status_code}: {resp.text[:300]}")

    try:
        issue = resp.json()
    except ValueError as exc:
        raise JiraError("Jira returned an unparseable response.") from exc

    fields = issue.get("fields", {})
    return {
        "key": issue.get("key", ticket_key),
        "summary": fields.get("summary", "") or "",
        "description": _extract_text(fields.get("description")),
        "acceptance_criteria": _extract_acceptance_criteria(issue),
        "status": (fields.get("status") or {}).get("name", ""),
    }


def check_connection(jira_url: str, email: str, api_token: str) -> tuple[bool, Optional[str]]:
    """Lightweight reachability check used by the Settings screen."""
    try:
        base = jira_url.rstrip("/")
        resp = requests.get(
            f"{base}/rest/api/3/myself",
            auth=(email, api_token),
            headers={"Accept": "application/json"},
            timeout=15,
        )
    except requests.RequestException as exc:
        return False, str(exc)
    if resp.status_code == 200:
        return True, None
    return False, f"HTTP {resp.status_code}"
