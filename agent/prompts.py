from __future__ import annotations


def build_prompt(observation: dict) -> str:
    return f"""
You are a document processing agent.

Your goal is to process the document correctly.

RULES:

* Identify missing fields
* Request missing information
* Validate before approval
* Do NOT approve incomplete documents
* Resolve within 2-3 steps

Available actions:

* request_info
* validate
* approve
* reject

Document:
{observation}

Return ONLY JSON:
{{
  "action_type": "...",
  "field": "...",
  "message": "..."
}}
""".strip()
