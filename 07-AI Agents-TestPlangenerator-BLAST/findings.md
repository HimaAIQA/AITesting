# Findings

Purpose

- Capture observations about Jira data, API behavior, fields to extract, and example requests used to fetch data.

Jira endpoints and fetch patterns

1) Fetch an issue by ID/key

- Endpoint (Jira Cloud REST API v3):
  GET https://{your-domain}.atlassian.net/rest/api/3/issue/{issueIdOrKey}

- Example curl (Bearer token):
  curl -s -H "Authorization: Bearer <JIRA_API_TOKEN>" \
    -H "Accept: application/json" \
    "https://your-domain.atlassian.net/rest/api/3/issue/PROJECT-123?fields=summary,description,labels,comment,attachment,customfield_*"

- Notes:
  - Replace <JIRA_API_TOKEN> with a scoped API token.
  - `fields` query param limits the fields returned and reduces payload.
  - `description` may be in Atlassian storage format (rich text). Consider converting or extracting plain text.

2) Fetch comments separately (paginated)

  curl -s -H "Authorization: Bearer <JIRA_API_TOKEN>" \
    -H "Accept: application/json" \
    "https://your-domain.atlassian.net/rest/api/3/issue/PROJECT-123/comment?startAt=0&maxResults=100"

- Notes: comments are paginated; iterate until returned `total` is covered.

3) Attachments

- Attachments are referenced in the issue fields; each attachment includes a content URL that may require the same authentication. Download or capture metadata as needed.

Useful fields to extract

- issue.key
- issue.fields.summary
- issue.fields.description
- issue.fields.labels
- issue.fields.issuetype.name (to tailor test-plan templates)
- issue.fields.priority
- issue.fields.customfield_* (project-specific data)
- comments (author, body, created)
- attachments (filename, content link, mimeType)

Parsing recommendations

- Use `fields=...` to reduce payload.
- For description in storage format, use a converter to plain text or extract key blocks (e.g., preconditions, acceptance criteria) by searching for common headings.
- Extract code blocks and steps if present — these often map directly to test steps.

Rate limiting and retry

- Jira Cloud enforces rate limits; implement exponential backoff and idempotent retries for GET requests.
- Record HTTP status codes and log headers like `Retry-After` when present.

Example jq-based extraction (after curl)

  curl -s -H "Authorization: Bearer <JIRA_API_TOKEN>" \
    -H "Accept: application/json" \
    "https://your-domain.atlassian.net/rest/api/3/issue/PROJECT-123?fields=summary,description,labels" \
  | jq '{key: .key, summary: .fields.summary, description: .fields.description}'

Security and privacy notes

- Avoid logging full issue descriptions when they may contain PII. Mask or redact sensitive fields in logs.
- Securely store API tokens; do not embed them in repo files.

Examples and test data

- Keep a set of representative Jira IDs (in a secure, non-public store) to exercise different issue types: feature/task/bug/epic.
- Record quirks in `progress.md` as they are discovered (e.g., description format, missing fields, customfields mapping).
