# metrics/e2e.py
from __future__ import annotations
from metrics.metrics import Stopwatch

class E2E:
    """Convenience wrapper to measure end-to-end handle() latency."""
    def __init__(self, name: str = "coordinator.handle"):
        self.name = name

    def measure(self):
        return Stopwatch(self.name, {})
