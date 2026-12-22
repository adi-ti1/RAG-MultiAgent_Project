# profiling/runner_instrumentation.py
from __future__ import annotations
from typing import Any
from metrics.metrics import Stopwatch
from agents import Runner

_original_run = None

def instrument_runner():
    """Monkey-patch Runner.run to capture latency per agent call."""
    global _original_run
    if _original_run is not None:
        return  # already instrumented

    _original_run = Runner.run

    async def _wrapped(agent: Any, content: str):
        agent_name = getattr(agent, "name", "Unknown")
        with Stopwatch("runner.run", {"agent": agent_name}):
            return await _original_run(agent, content)

    Runner.run = _wrapped  # type: ignore
