# tests/test_router.py
import pytest

@pytest.mark.asyncio
async def test_router_to_knowledge(coordinator):
    agent, reason = await coordinator.decide_agent("what is RAG?")
    assert agent == "Knowledge"
    assert isinstance(reason, str)

@pytest.mark.asyncio
async def test_router_to_action_by_phrase(coordinator):
    agent, reason = await coordinator.decide_agent("schedule a meeting for me")
    # You added rules for schedule->Action in your router instructions (optional).
    # If you didn't, change expectation to Reasoner and update the rule later.
    assert agent in ("Action", "Reasoner")

@pytest.mark.asyncio
async def test_router_default_reasoner(coordinator):
    agent, _ = await coordinator.decide_agent("help me think through plan")
    assert agent == "Reasoner"
