from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from env.grader import grade_workflow
from env.models import Action, Observation
from env.reward import calculate_reward
from env.state_manager import StateManager


class DocumentWorkflowEnv:
    def __init__(self, data_path: str | None = None, max_steps: int = 5) -> None:
        root = Path(__file__).resolve().parents[1]
        self.data_path = Path(data_path) if data_path else root / "data" / "documents.json"
        self.max_steps = max_steps
        self.state_manager = StateManager()
        self._documents = self._load_documents()
        self._done = False
        self._last_action: str | None = None

    def _load_documents(self) -> list[dict[str, Any]]:
        with self.data_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _build_observation(self) -> Observation:
        state = self.state_manager.get_state()
        doc = state["current_document"]
        return Observation(
            document_id=doc["document_id"],
            type=doc["type"],
            amount=doc["amount"],
            vendor=doc["vendor"],
            po_number=doc.get("po_number"),
            signature=doc["signature"],
            tax_valid=doc["tax_valid"],
            status=state["status"],
            history=state["history"],
        )

    @staticmethod
    def _missing_fields(document: dict[str, Any]) -> list[str]:
        issues: list[str] = []
        if document.get("po_number") is None:
            issues.append("po_number")
        if not document.get("signature", False):
            issues.append("signature")
        if not document.get("tax_valid", False):
            issues.append("tax_valid")
        return issues

    def _is_valid(self) -> bool:
        doc = self.state_manager.get_state()["current_document"]
        return len(self._missing_fields(doc)) == 0

    def reset(self, task_type: str) -> Observation:
        matching = [d for d in self._documents if d.get("difficulty") == task_type]
        if not matching:
            raise ValueError(f"No documents found for task_type='{task_type}'")
        # Deterministic selection: always pick first matching document.
        document = matching[0]
        self.state_manager.reset_state(document)
        self._done = False
        self._last_action = None
        return self._build_observation()

    def step(self, action: Action) -> tuple[Observation, float, bool, dict[str, Any]]:
        if self._done:
            raise RuntimeError("Episode already done. Call reset(task_type) before step().")

        action_text = f"{action.action_type}|{action.field}|{action.message}"
        repeated_action = action_text == self._last_action
        self._last_action = action_text
        self.state_manager.update_state(action_text)

        state = self.state_manager.get_state()
        document = state["current_document"]
        missing = self._missing_fields(document)

        wrong_approval = False
        if action.action_type == "request_info":
            if action.field in {"po_number", "signature", "tax_valid"}:
                if action.field == "po_number":
                    document["po_number"] = document.get("po_number") or "PO-CORRECTED"
                elif action.field == "signature":
                    document["signature"] = True
                elif action.field == "tax_valid":
                    document["tax_valid"] = True
                self.state_manager.current_document = document

        elif action.action_type == "approve":
            if missing:
                wrong_approval = True
                self.state_manager.set_status("rejected")
            else:
                self.state_manager.set_status("approved")
            self._done = True

        elif action.action_type == "reject":
            self.state_manager.set_status("rejected")
            self._done = True

        elif action.action_type == "validate":
            pass

        if self.state_manager.get_state()["step_count"] >= self.max_steps and not self._done:
            self._done = True
            self.state_manager.set_status("resolved")

        current_state = self.state_manager.get_state()
        reward = calculate_reward(
            action=action,
            done=self._done,
            step_count=current_state["step_count"],
            wrong_approval=wrong_approval,
            repeated_action=repeated_action,
        )

        grade = grade_workflow(
            document=current_state["current_document"],
            history=current_state["history"],
            final_status=current_state["status"],
        )

        info = {
            "issues_remaining": self._missing_fields(current_state["current_document"]),
            "grade": grade,
            "status": current_state["status"],
        }
        return self._build_observation(), reward, self._done, info

    def state(self) -> dict[str, Any]:
        return self.state_manager.get_state()
