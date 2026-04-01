from __future__ import annotations

from env.models import Action


def calculate_reward(
    action: Action,
    done: bool,
    step_count: int,
    wrong_approval: bool,
    repeated_action: bool,
) -> float:
    reward = 0.0

    if action.action_type == "request_info":
        reward += 0.3

    if action.action_type == "validate":
        reward += 0.3

    if action.action_type == "approve":
        reward += 0.5

    if action.action_type == "reject":
        reward += 0.5

    if done and step_count <= 3:
        reward += 0.2

    if wrong_approval:
        reward -= 0.5

    if repeated_action:
        reward -= 0.3

    return reward
