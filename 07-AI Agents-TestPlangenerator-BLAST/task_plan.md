# Task Plan

Purpose

- Document checklists, milestones, and acceptance criteria for the Test Plan Creator project (generate test plans from a Jira ID).

Milestones

1. Discovery and data access
   - Acquire Jira API credentials and permissions
   - Verify accessible fields for example issues (summary, description, labels, custom fields, comments, attachments)
2. Data modeling
   - Define input schema (what is extracted from Jira)
   - Define output schema (test plan structure)
3. Prototype
   - Implement Jira fetch functions
   - Map Jira fields to test-plan schema
   - Create an LLM prompt to convert mapped data into a test plan
4. Validation and QA
   - Add unit and integration tests for fetch and mapping
   - Create evaluation dataset and quality checks
5. Productionization
   - CI/CD pipeline, logging, monitoring
   - Rate-limit handling and retries
   - Deployment and access control

Checklist

- [ ] Create sandbox Jira account or API token for development
- [ ] Implement Jira fetch module
- [ ] Implement mapping layer
- [ ] Draft LLM prompt template and examples
- [ ] Implement test harness and evaluation metrics
- [ ] Add automated tests and include in CI
- [ ] Document runbooks and troubleshooting steps
- [ ] Provide privacy/safety review for exported test plans

Acceptance criteria

- Given a valid Jira ID, the system returns a structured test plan that includes: title, objectives, preconditions, setup steps, test cases (with steps and expected results), and estimated duration.
- Outputs pass automated schema validation and basic quality rules (no PII leaked, minimum 3 test cases for feature-type issues, required fields present).
- Fetching a Jira issue is authenticated and handles common edge cases (missing fields, attachments).

Dependencies

- Jira API access
- LLM provider access (API key)
- Storage for artifacts (optional)

Next steps (short term)

- Create a minimal working example that fetches one Jira ID and maps data to the output schema
- Draft a few prompt examples and run manual evaluations

Notes

- Use the `progress.md` to log time-based progress; keep `findings.md` for observations about Jira responses and API quirks.
