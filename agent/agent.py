from __future__ import annotations

import json
import os
from typing import Any

from dotenv import load_dotenv
from google import genai
from pydantic import ValidationError

from agent.prompts import build_prompt
from env.models import Action, Observation


class DocumentWorkflowAgent:
    def __init__(self, model_name: str = "gemini-3-flash-preview") -> None:
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing in .env")
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name

    @staticmethod
    def _extract_json(text: str) -> dict[str, Any]:
        text = text.strip()
        if text.startswith("```"):
            lines = [line for line in text.splitlines() if not line.strip().startswith("```")]
            text = "\n".join(lines).strip()
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise ValueError("No JSON object found in model response.")
        return json.loads(text[start : end + 1])

    @staticmethod
    def _fallback_action(observation: Observation) -> Action:
        if observation.po_number is None:
            return Action(action_type="request_info", field="po_number", message="PO number missing.")
        if not observation.signature:
            return Action(action_type="request_info", field="signature", message="Signature missing.")
        if not observation.tax_valid:
            return Action(action_type="request_info", field="tax_valid", message="Tax details invalid.")
        if not any("validate" in entry for entry in observation.history):
            return Action(action_type="validate", field=None, message="Validating document.")
        return Action(action_type="approve", field=None, message="Document approved.")

    def act(self, observation: Observation) -> Action:
        prompt = build_prompt(observation.model_dump())
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
            )
            raw_text = response.text if response and response.text else "{}"
            payload = self._extract_json(raw_text)
            return Action(**payload)
        except (json.JSONDecodeError, ValidationError, ValueError, AttributeError):
            return self._fallback_action(observation)
