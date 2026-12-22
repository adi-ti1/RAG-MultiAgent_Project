# tests/conftest.py
import types
import pytest
import asyncio

from registry import AgentRegistry
from agent.reasoner_agent import reasoner
from agent.knowledge_agent import knowledge
from agent.action_agent import action
from agent.coordinator_agent import Coordinator

# Simple Result shim to mimic Runner.run(...) return shape
class _FakeResult:
    def __init__(self, text: str):
        self.final_output = text

@pytest.fixture
def registry() -> AgentRegistry:
    reg = AgentRegistry()
    reg.register(reasoner)
    reg.register(knowledge)
    reg.register(action)
    return reg

@pytest.fixture
def coordinator(registry: AgentRegistry) -> Coordinator:
    return Coordinator(registry)

@pytest.fixture
def fake_runner(monkeypatch):
    """
    Monkeypatch Runner.run(agent, content) to return deterministic outputs.
    You can customize per-agent behavior inside tests if needed.
    """
    from agents import Runner

    async def _run(agent, content: str):
        name = getattr(agent, "name", "Unknown")
        if name == "Reasoner":
            return _FakeResult("1. Understand goal\n2. Propose steps\n\nFinal: Use calendar + docs.")
        if name == "Knowledge":
            return _FakeResult("KB: No new facts required. Prior context sufficient.")
        if name == "Action":
            # Simulate a terse action result
            return _FakeResult("Scheduled tentative slot and prepared notes draft.")
        if name == "Aggregator":
            return _FakeResult("- Merge best points\n- Keep concrete\n\nRecommendation: Do the simplest next step.")
        # Router or anything else
        return _FakeResult("OK")

    monkeypatch.setattr(Runner, "run", _run)
    return _run

@pytest.fixture
def fake_calendar_provider(monkeypatch):
    # Patch the instances inside tools.automation_tools to avoid Google calls
    import tools.automation_tools as auto

    class _Cal:
        async def find_slots_first_fit(self, duration_min=30, days=5):
            return [{"start": "2025-11-04T09:00:00+00:00", "end": "2025-11-04T09:30:00+00:00"}]
        async def create_event(self, title, start, end, attendees, location, description):
            return {"id": "evt_test_1", "htmlLink": "https://calendar.google.com/event?eid=TEST", "summary": title}

    auto._cal = _Cal()  # replace global in module

@pytest.fixture
def fake_docs_provider(monkeypatch):
    import tools.automation_tools as auto

    class _Docs:
        def __init__(self):
            self._store = {"src123": {"markdown": "Agenda\n- Intro\n- Updates"},}
        async def fetch(self, doc_id: str):
            return self._store.get(doc_id, {"markdown": ""})
        async def create(self, title: str, markdown: str):
            self._store["newdoc"] = {"markdown": markdown}
            return {"id": "newdoc", "title": title}
        async def append(self, doc_id: str, markdown: str):
            cur = self._store.setdefault(doc_id, {"markdown": ""})
            cur["markdown"] += "\n" + markdown
            return {"id": doc_id, "appended": True}

    auto._docs = _Docs()

@pytest.fixture
def fake_reasoner_summarizer(monkeypatch):
    # Make summarize_via_reasoner produce stable output
    import tools.automation_tools as auto
    async def _sum(text: str) -> str:
        return "• Key 1\n• Key 2\n• Key 3\nTakeaway: Keep it simple."
    monkeypatch.setattr(auto, "summarize_via_reasoner", _sum)
