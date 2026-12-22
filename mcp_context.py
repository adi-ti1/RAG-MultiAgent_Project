# mcp_context.py
from typing import Dict

class MCPContext:
    """Very small shared context store for recent agent outputs (MCP-ish)."""

    def __init__(self, max_entries: int = 10):
        self._data: Dict[str, str] = {}
        self._max = max_entries

    def update(self, agent_name: str, info: str):
        if len(self._data) >= self._max and agent_name not in self._data:
            # simple bound: drop an arbitrary first key
            first = next(iter(self._data.keys()))
            self._data.pop(first, None)
        self._data[agent_name] = (info or "").strip()

    def merge(self) -> str:
        if not self._data:
            return "No shared context yet."
        lines = [f"{k}: {v}" for k, v in self._data.items()]
        return " | ".join(lines)

    def summary(self) -> str:
        if not self._data:
            return "🧠 Shared Context: (empty)"
        parts = [f"{k} → {v}" for k, v in self._data.items()]
        return "🧠 Shared Context:\n" + "\n".join(parts)

    def clear(self):
        self._data.clear()
