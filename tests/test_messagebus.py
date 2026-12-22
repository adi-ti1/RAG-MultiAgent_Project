# tests/test_messagebus.py
import pytest
from messaging import MessageBus, make_envelope

@pytest.mark.asyncio
async def test_send_pair_creates_thread(registry, fake_runner):
    bus = MessageBus(registry)
    seed = make_envelope("User", "Coordinator", "Goal: test A2A")
    bus.seed(seed)
    out_env, reply_env = await bus.send_pair("Coordinator", "Reasoner", "Hello", thread_id=seed["thread_id"])
    assert out_env["thread_id"] == reply_env["thread_id"] == seed["thread_id"]
    msgs = bus.get_thread(seed["thread_id"])
    assert len(msgs) >= 2  # outbound + reply
