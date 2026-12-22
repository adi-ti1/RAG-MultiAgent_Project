# utils/runner_stub.py
"""
Lightweight Runner stub for demo and non-LLM environments.
Used by tools and messaging modules to simulate agent execution.
"""

class Runner:
    @staticmethod
    async def run(agent, message: str):
        """Simulate an asynchronous agent execution."""
        class Result:
            final_output = f"[Simulated output from {getattr(agent, 'name', 'Agent')}] → {message}"
        return Result()
