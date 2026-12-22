# tests/test_taskflow.py
import pytest
from a2a_flow import TaskFlow

@pytest.mark.asyncio
async def test_taskflow_runs_end_to_end(registry, fake_runner):
    tf = TaskFlow(registry)
    res = await tf.run("Find a time and prepare notes")
    assert res["ok"] is True
    assert len(res["plan"]) == 3
    assert len(res["steps"]) == 3
    assert isinstance(res["final"], str)
    # Each step has score & notes
    for s in res["steps"]:
        assert "score" in s and "notes" in s
