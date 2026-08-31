# LLM Design, Schemas & Architecture

Purpose

- Capture input/output schemas, prompt design rules, architecture decisions, and quality checks for converting Jira issues into structured test plans using an LLM.

Input schema (what the mapper provides to the LLM)

```json
{
  "jira_id": "PROJECT-123",
  "title": "Short summary",
  "description": "Plain-text description (converted from storage format)",
  "labels": ["label1", "label2"],
  "issuetype": "Bug|Task|Story",
  "priority": "High|Medium|Low",
  "custom_fields": {"component": "UI", "business_area": "Payments"},
  "comments": [{"author":"alice","body":"...","created":"2026-08-01T12:00:00Z"}],
  "attachments": [{"filename":"screenshot.png","url":"https://..."}]
}
```

Output schema (the expected structured test plan)

```json
{
  "test_plan_title": "...",
  "objectives": ["..."],
  "preconditions": ["..."],
  "setup_steps": ["..."],
  "test_cases": [
    {
      "id": "TP-1",
      "title": "...",
      "preconditions": ["..."],
      "steps": ["step 1", "step 2"],
      "expected_result": "...",
      "estimated_duration_minutes": 5
    }
  ],
  "notes": "..."
}
```

Prompting guidance

- Provide the LLM with a clear instruction block + the mapped issue JSON.
- Include rules such as: maximum N test cases, required fields per test case, tone/format, and anything to avoid (no PII or internal links).
- Use examples (few-shot) showing input->output pairs to guide the model toward desired structure.
- Keep prompts versioned (store prompt text + examples) so changes can be audited.

Quality rules and validators

- Schema validation: verify required fields are present and types match.
- Heuristic checks: each test case must have at least 2 steps and a non-empty expected_result.
- Consistency checks: test_plan_title should include or reference the Jira ID or short title.
- Safety: redact or flag PII; run a PII detector on the output.

Architecture

- Mapper layer: converts Jira JSON into the input schema (sanitization, extraction, annotation)
- Prompt service: composes prompt with schema and examples, calls LLM API, and receives structured response
- Validator: schema and heuristic checks; attempts correction or retries with augmented prompt if validation fails
- Storage and provenance: save raw Jira payload, mapped input, prompt used, model response, and final validated plan for auditing
- Monitoring: track model latency, errors, quality metrics (e.g., acceptance rate), and drift over time

Where the LLM runs

- Options:
  - Hosted LLM provider (OpenAI / Anthropic / Azure): simpler, managed service
  - Self-hosted (Llama/Alpaca on infra): more control and privacy but requires ops
- Choose based on data sensitivity and latency requirements. For PII-sensitive projects, consider self-hosted or strict filtering.

Versioning and experiment tracking

- Store prompt templates, example seeds, and model versions in a prompt registry (e.g., git-tracked folder or DB table).
- Track evaluation results per prompt/model combination.

Human-in-the-loop

- Provide a review UI where generated plans can be accepted, edited, and re-submitted to improve examples.
- Record reviewer feedback to use as supervised fine-tuning or few-shot examples.

Metrics and evaluation

- Precision-like metrics: percent of generated test cases that are actionable and pass schema checks
- Human evaluation: sample-based ratings (1-5) for relevance and completeness
- Automation coverage: percent of Jira issues that return a valid test plan without human edits

Privacy & Security

- Strip or redact any PII from inputs before sending to external LLMs.
- Minimize stored sensitive data; encrypt storage and restrict access.

Appendix: Example prompt skeleton

- System/Instruction: Convert the following Jira issue JSON into a structured test plan. Follow the output schema strictly. Do not add unauthorized internal links or PII.
- Few-shot examples: 2-3 input -> output pairs
- Input: the mapped JSON
- Constraints: max 6 test cases, each test case must include id, steps (>=2), expected_result

