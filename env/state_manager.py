from __future__ import annotations

from copy import deepcopy
from typing import Any, Optional


class StateManager:
    def __init__(self) -> None:
        self.current_document: Optional[dict[str, Any]] = None
        self.history: list[str] = []
        self.status: str = "open"
        self.step_count: int = 0

    def reset_state(self, document: dict[str, Any]) -> None:
        self.current_document = deepcopy(document)
        self.history = []
        self.status = "open"
        self.step_count = 0

    def update_state(self, action_text: str) -> None:
        self.step_count += 1
        self.history.append(action_text)
        if self.step_count > 0 and self.status == "open":
            self.status = "in_progress"

    def set_status(self, status: str) -> None:
        self.status = status

    def get_state(self) -> dict[str, Any]:
        return {
            "current_document": deepcopy(self.current_document),
            "history": list(self.history),
            "status": self.status,
            "step_count": self.step_count,
        }
