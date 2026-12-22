# # tools/automation_tools.py
# from typing import List, Optional, Dict, Any
# from agents import function_tool
# from mcp_demo.providers_google import GoogleCalendarProvider, GoogleDocsProvider
# # from mcp_demo.providers_google_readonly import GoogleCalendarReadOnly, GoogleDocsReadOnly 

# _cal = GoogleCalendarProvider()
# _docs = GoogleDocsProvider()

# async def _summarize_stub(text: str) -> str:
#     # Keep it super simple for the demo (swap with your summarizer later).
#     return "Concise summary of the document."

# @function_tool
# async def schedule_meeting(title: str,
#                            attendees: List[str],
#                            duration_min: int = 30,
#                            days_window: int = 5,
#                            location: Optional[str] = None) -> Dict[str, Any]:
#     """Find first free 9–5 slot in the next N days and create a Calendar event."""
#     slots = await _cal.find_slots_first_fit(duration_min=duration_min, days=days_window)
#     if not slots:
#         return {"ok": False, "message": "No free slots found."}
#     s, e = slots[0]["start"], slots[0]["end"]
#     evt = await _cal.create_event(title, s, e, attendees, location, "Scheduled via Agent")
#     return {"ok": True, "chosen_slot": {"start": s, "end": e}, "event": evt}

# @function_tool
# async def doc_notes(doc_id: str, new_title: Optional[str] = None) -> Dict[str, Any]:
#     """Read a Doc, summarize it, then create a new Doc OR append notes to the same Doc."""
#     src = await _docs.fetch(doc_id)
#     content = src.get("markdown") or ""
#     if not content:
#         return {"ok": False, "message": "Source doc is empty."}
#     summary = await _summarize_stub(content)
#     notes_md = f"# Notes\n\n**Summary**\n\n{summary}\n"
#     if new_title:
#         created = await _docs.create(new_title, notes_md)
#         return {"ok": True, "created_id": created["id"], "summary": summary}
#     await _docs.append(doc_id, notes_md)
#     return {"ok": True, "appended": True, "summary": summary}






# tools/automation_tools.py
from typing import List, Optional, Dict, Any
#from agent import function_tool, Runner

#from agent import Runner
from utils.runner_stub import Runner

from tools.function_tool import function_tool


from mcp_demo.providers_google import GoogleCalendarProvider, GoogleDocsProvider
from agent.reasoner_agent import reasoner  # use your existing Reasoner agent

_cal = GoogleCalendarProvider()
_docs = GoogleDocsProvider()

async def summarize_via_reasoner(text: str) -> str:
    """Ask the Reasoner agent to make real notes."""
    prompt = (
        "Summarize the following content into:\n"
        "- 5 concise bullet points capturing key facts (names/dates kept), and\n"
        "- 1 final single-sentence takeaway starting with 'Takeaway:'.\n"
        "Keep it crisp, no fluff."
    )
    result = await Runner.run(reasoner, f"{prompt}\n\n---\n{text}\n---")
    return (result.final_output or "").strip()

@function_tool
async def schedule_meeting(title: str,
                           attendees: List[str],
                           duration_min: int = 30,
                           days_window: int = 5,
                           location: Optional[str] = None) -> Dict[str, Any]:
    """Find first free 9–5 slot in the next N days and create a Calendar event."""
    slots = await _cal.find_slots_first_fit(duration_min=duration_min, days=days_window)
    if not slots:
        return {"ok": False, "message": "No free slots found."}
    s, e = slots[0]["start"], slots[0]["end"]
    evt = await _cal.create_event(title, s, e, attendees, location, "Scheduled via Agent")
    return {"ok": True, "chosen_slot": {"start": s, "end": e}, "event": evt}

@function_tool
async def doc_notes(
    doc_id: str,
    new_title: Optional[str] = None,
    user_notes: Optional[str] = None,       # NEW: append your own notes
    auto_summarize: bool = True             # NEW: toggle summarizer on/off
) -> Dict[str, Any]:
    """
    Read a Doc, optionally summarize it with the Reasoner, and then
    create a new Doc OR append notes to the same Doc.

    - If user_notes is provided, include them under a 'User Notes' section.
    - If auto_summarize is True, include a generated summary.
    """
    src = await _docs.fetch(doc_id)
    content = src.get("markdown") or ""
    if not content and not user_notes:
        return {"ok": False, "message": "Source doc is empty and no user_notes were provided."}

    parts: List[str] = ["\n"]
    if auto_summarize and content:
        summary = await summarize_via_reasoner(content)
        parts.append("**Summary**\n\n" + (summary or "_(no summary produced)_") + "\n")
    else:
        summary = None

    if user_notes:
        parts.append( user_notes.strip() + "\n")

    notes_md = "\n".join(parts)

    if new_title:
        created = await _docs.create(new_title, notes_md)
        return {"ok": True, "created_id": created["id"], "summary": summary, "included_user_notes": bool(user_notes)}

    await _docs.append(doc_id, notes_md)
    return {"ok": True, "appended": True, "summary": summary, "included_user_notes": bool(user_notes)}



# # tools/automation_tools.py
# from typing import List, Optional, Dict, Any
# from agents import function_tool, Runner
# from mcp_demo.providers_google import GoogleCalendarProvider, GoogleDocsProvider
# from agent.reasoner_agent import reasoner

# _cal = GoogleCalendarProvider()
# _docs = GoogleDocsProvider()

# async def summarize_via_reasoner(text: str) -> str:
#     prompt = (
#         "Summarize the following content into:\n"
#         "- 5 concise bullet points capturing key facts (names/dates kept), and\n"
#         "- 1 final single-sentence takeaway starting with 'Takeaway:'.\n"
#         "Keep it crisp, no fluff."
#     )
#     result = await Runner.run(reasoner, f"{prompt}\n\n---\n{text}\n---")
#     return (result.final_output or "").strip()


# # ---------- PLAIN IMPLEMENTATIONS (for tests & internal use) ----------

# async def schedule_meeting_impl(
#     title: str,
#     attendees: List[str],
#     duration_min: int = 30,
#     days_window: int = 5,
#     location: Optional[str] = None,
# ) -> Dict[str, Any]:
#     slots = await _cal.find_slots_first_fit(duration_min=duration_min, days=days_window)
#     if not slots:
#         return {"ok": False, "message": "No free slots found."}
#     s, e = slots[0]["start"], slots[0]["end"]
#     evt = await _cal.create_event(title, s, e, attendees, location, "Scheduled via Agent")
#     return {"ok": True, "chosen_slot": {"start": s, "end": e}, "event": evt}


# async def doc_notes_impl(
#     doc_id: str,
#     new_title: Optional[str] = None,
#     user_notes: Optional[str] = None,
#     auto_summarize: bool = True,
# ) -> Dict[str, Any]:
#     src = await _docs.fetch(doc_id)
#     content = src.get("markdown") or ""
#     if not content and not user_notes:
#         return {"ok": False, "message": "Source doc is empty and no user_notes were provided."}

#     parts: List[str] = ["# Notes\n"]

#     summary = None
#     if auto_summarize and content:
#         summary = await summarize_via_reasoner(content)
#         parts.append("**Summary**\n\n" + (summary or "_(no summary produced)_") + "\n")

#     if user_notes:
#         parts.append("**User Notes**\n\n" + user_notes.strip() + "\n")

#     notes_md = "\n".join(parts)

#     if new_title:
#         created = await _docs.create(new_title, notes_md)
#         return {"ok": True, "created_id": created["id"], "summary": summary, "included_user_notes": bool(user_notes)}

#     await _docs.append(doc_id, notes_md)
#     return {"ok": True, "appended": True, "summary": summary, "included_user_notes": bool(user_notes)}


# # ---------- TOOL WRAPPERS (for agents) ----------

# @function_tool
# async def schedule_meeting(
#     title: str,
#     attendees: List[str],
#     duration_min: int = 30,
#     days_window: int = 5,
#     location: Optional[str] = None,
# ) -> Dict[str, Any]:
#     return await schedule_meeting_impl(title, attendees, duration_min, days_window, location)


# @function_tool
# async def doc_notes(
#     doc_id: str,
#     new_title: Optional[str] = None,
#     user_notes: Optional[str] = None,
#     auto_summarize: bool = True,
# ) -> Dict[str, Any]:
#     return await doc_notes_impl(doc_id, new_title, user_notes, auto_summarize)


# # helpful exports for tests
# __all__ = [
#     "schedule_meeting", "doc_notes",               # tool objects (for runtime)
#     "schedule_meeting_impl", "doc_notes_impl",     # plain callables (for tests)
#     "summarize_via_reasoner",
# ]


@function_tool
async def send_email(to: str, subject: str, body: str) -> Dict[str, Any]:
    """Send an email via Gmail."""
    from mcp_demo.providers_google import GmailProvider
    gmail = GmailProvider()
    return await gmail.send_email(to=to, subject=subject, body=body)
