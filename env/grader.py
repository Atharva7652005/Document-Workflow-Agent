from __future__ import annotations

from typing import Any


def _has_issues(document: dict[str, Any]) -> bool:
    return (
        document.get("po_number") is None
        or not document.get("signature", False)
        or not document.get("tax_valid", False)
    )


def grade_workflow(
    document: dict[str, Any],
    history: list[str],
    final_status: str,
) -> float:
    has_issues = _has_issues(document)
    did_validate = any("validate" in entry for entry in history)
    did_request_info = any("request_info" in entry for entry in history)
    ended_approved = final_status == "approved"
    ended_rejected = final_status == "rejected"

    if not has_issues and did_validate and ended_approved:
        return 1.0

    if has_issues and (did_request_info or did_validate) and (ended_rejected or ended_approved):
        return 0.5

    return 0.0
