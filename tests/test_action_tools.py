# tests/test_action_tools.py
import pytest
import asyncio
# from tools.automation_tools import schedule_meeting
from tools.automation_tools import schedule_meeting_impl as schedule_meeting


@pytest.mark.asyncio
async def test_schedule_meeting(fake_calendar_provider):
    res = await schedule_meeting(
        title="Project Sync",
        attendees=["a@example.com", "b@example.com"],
        duration_min=30,
        days_window=3,
        location="Zoom"
    )
    assert res["ok"] is True
    assert "chosen_slot" in res and "event" in res
    assert res["event"]["htmlLink"].startswith("https://")
