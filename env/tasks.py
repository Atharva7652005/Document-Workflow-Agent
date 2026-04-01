from __future__ import annotations


TASKS: dict[str, str] = {
    "easy": "Document has only missing PO issue.",
    "medium": "Document has signature or tax issue.",
    "hard": "Document has multiple issues (PO + signature + tax).",
}


def task_description(task_type: str) -> str:
    return TASKS.get(task_type, "Unknown task.")
