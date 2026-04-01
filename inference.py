from __future__ import annotations

from agent.agent import DocumentWorkflowAgent
from env.environment import DocumentWorkflowEnv


def run_task(task_type: str) -> None:
    env = DocumentWorkflowEnv()
    agent = DocumentWorkflowAgent()

    obs = env.reset(task_type)
    done = False
    total_reward = 0.0

    print(f"\n=== Running task: {task_type} ===")
    print(f"Initial observation: {obs.model_dump()}")

    while not done:
        action = agent.act(obs)
        obs, reward, done, info = env.step(action)
        total_reward += reward
        print(f"Action: {action.model_dump()} | Reward: {reward:.2f} | Done: {done}")
        print(f"Info: {info}")

    print(f"Total reward for {task_type}: {total_reward:.2f}")
    print(f"Final state: {env.state()}")


def main() -> None:
    for task in ("easy", "medium", "hard"):
        run_task(task)


if __name__ == "__main__":
    main()
