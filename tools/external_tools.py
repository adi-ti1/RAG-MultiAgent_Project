# # tools/external_tools.py
# #from agent import function_tool
# from mcp_demo.providers_google_readonly import GoogleCalendarReadOnly, GoogleDocsReadOnly 

# from tools.function_tool import function_tool



# _calendar = GoogleCalendarReadOnly()
# _docs = GoogleDocsReadOnly()

# @function_tool
# async def gcal_list_next_week() -> str:
#     """List calendar events for the next 7 days (Google Calendar, read-only)."""
#     events = await _calendar.list_events_next_week()
#     if not events:
#         return "No events in the next 7 days."
#     lines = []
#     for ev in events[:10]:  # limit output for UI
#         start = ev["start"].get("dateTime") or ev["start"].get("date")
#         title = ev.get("summary", "(no title)")
#         lines.append(f"- {start} → {title}")
#     return "Your upcoming events:\n" + "\n".join(lines)

# @function_tool
# async def gdocs_read(doc_id: str) -> str:
#     """Read text from a Google Doc by ID (read-only)."""
#     text = await _docs.fetch_doc_text(doc_id)
#     if not text:
#         return f"Doc {doc_id} is empty or not readable."
#     return (text[:800] + "\n...[truncated]") if len(text) > 800 else text



# tools/external_tools.py

# import os
# from tools.function_tool import function_tool

# # Optional Google integration flag
# ENABLE_GOOGLE = os.getenv("ENABLE_GOOGLE", "0").lower() in ("1", "true", "yes")

# if ENABLE_GOOGLE:
#     try:
#         from mcp_demo.providers_google_readonly import GoogleCalendarReadOnly, GoogleDocsReadOnly
#         _calendar = GoogleCalendarReadOnly()
#         _docs = GoogleDocsReadOnly()
#         GOOGLE_READY = True
#     except Exception as e:
#         GOOGLE_READY = False
#         _calendar = None
#         _docs = None
#         print(f"[Warning] Google integrations disabled due to error: {e}")
# else:
#     GOOGLE_READY = False
#     _calendar = None
#     _docs = None


# @function_tool
# async def gcal_list_next_week() -> str:
#     """List calendar events for the next 7 days (Google Calendar, read-only)."""
#     if not GOOGLE_READY:
#         return (
#             "Google Calendar integration is disabled.\n"
#             "To enable it, set ENABLE_GOOGLE=1 and add Google credentials in Streamlit Secrets."
#         )

#     events = await _calendar.list_events_next_week()
#     if not events:
#         return "No events in the next 7 days."

#     lines = []
#     for ev in events[:10]:  # limit output for UI readability
#         start = ev["start"].get("dateTime") or ev["start"].get("date")
#         title = ev.get("summary", "(no title)")
#         lines.append(f"- {start} → {title}")
#     return "Your upcoming events:\n" + "\n".join(lines)


# @function_tool
# async def gdocs_read(doc_id: str) -> str:
#     """Read text from a Google Doc by ID (read-only)."""
#     if not GOOGLE_READY:
#         return (
#             "Google Docs integration is disabled.\n"
#             "To enable it, set ENABLE_GOOGLE=1 and add Google credentials in Streamlit Secrets."
#         )

#     text = await _docs.fetch_doc_text(doc_id)
#     if not text:
#         return f"Doc {doc_id} is empty or not readable."

#     return (text[:800] + "\n...[truncated]") if len(text) > 800 else text



# tools/external_tools.py

# import os
# from tools.function_tool import function_tool

# # Optional Google integration flag (enable only when credentials exist)
# ENABLE_GOOGLE = os.getenv("ENABLE_GOOGLE", "0").lower() in ("1", "true", "yes")

# if ENABLE_GOOGLE:
#     try:
#         from mcp_demo.providers_google_readonly import GoogleCalendarReadOnly, GoogleDocsReadOnly
#         _calendar = GoogleCalendarReadOnly()
#         _docs = GoogleDocsReadOnly()
#         GOOGLE_READY = True
#     except Exception as e:
#         GOOGLE_READY = False
#         _calendar = None
#         _docs = None
#         print(f"[Warning] Google integrations disabled due to error: {e}")
# else:
#     GOOGLE_READY = False
#     _calendar = None
#     _docs = None


# @function_tool
# async def gcal_list_next_week() -> str:
#     """List calendar events for the next 7 days (Google Calendar, read-only)."""
#     if not GOOGLE_READY:
#         return (
#             "Google Calendar integration is disabled.\n"
#             "To enable it, set ENABLE_GOOGLE=1 and add Google credentials in Streamlit Secrets."
#         )

#     events = await _calendar.list_events_next_week()
#     if not events:
#         return "No events in the next 7 days."

#     lines = []
#     for ev in events[:10]:  # limit output for UI readability
#         start = ev["start"].get("dateTime") or ev["start"].get("date")
#         title = ev.get("summary", "(no title)")
#         lines.append(f"- {start} → {title}")
#     return "Your upcoming events:\n" + "\n".join(lines)


# @function_tool
# async def gdocs_read(doc_id: str) -> str:
#     """Read text from a Google Doc by ID (read-only)."""
#     if not GOOGLE_READY:
#         return (
#             "Google Docs integration is disabled.\n"
#             "To enable it, set ENABLE_GOOGLE=1 and add Google credentials in Streamlit Secrets."
#         )

#     text = await _docs.fetch_doc_text(doc_id)
#     if not text:
#         return f"Doc {doc_id} is empty or not readable."

#     return (text[:800] + "\n...[truncated]") if len(text) > 800 else text


# tools/external_tools.py
import os
from tools.function_tool import function_tool

ENABLE_GOOGLE = os.getenv("ENABLE_GOOGLE", "0").lower() in ("1", "true", "yes")
GOOGLE_READY = False
_calendar = None
_docs = None


@function_tool
async def gcal_list_next_week() -> str:
    """List calendar events for the next 7 days (Google Calendar, read-only)."""
    global GOOGLE_READY, _calendar

    # Lazy import only when needed
    if not GOOGLE_READY and ENABLE_GOOGLE:
        try:
            from mcp_demo.providers_google_readonly import GoogleCalendarReadOnly
            _calendar = GoogleCalendarReadOnly()
            GOOGLE_READY = True
        except Exception as e:
            return f"⚠️ Google Calendar unavailable: {e}"

    if not ENABLE_GOOGLE:
        return (
            "Google Calendar integration is disabled.\n"
            "Set ENABLE_GOOGLE=1 and add Google credentials in Streamlit Secrets to enable it."
        )

    if not _calendar:
        return "Google Calendar service could not be initialized."

    events = await _calendar.list_events_next_week()
    if not events:
        return "No events in the next 7 days."

    lines = []
    for ev in events[:10]:
        start = ev["start"].get("dateTime") or ev["start"].get("date")
        title = ev.get("summary", "(no title)")
        lines.append(f"- {start} → {title}")
    return "Your upcoming events:\n" + "\n".join(lines)


@function_tool
async def gdocs_read(doc_id: str) -> str:
    """Read text from a Google Doc by ID (read-only)."""
    global GOOGLE_READY, _docs

    # Lazy import only when needed
    if not GOOGLE_READY and ENABLE_GOOGLE:
        try:
            from mcp_demo.providers_google_readonly import GoogleDocsReadOnly
            _docs = GoogleDocsReadOnly()
            GOOGLE_READY = True
        except Exception as e:
            return f"⚠️ Google Docs unavailable: {e}"

    if not ENABLE_GOOGLE:
        return (
            "Google Docs integration is disabled.\n"
            "Set ENABLE_GOOGLE=1 and add Google credentials in Streamlit Secrets to enable it."
        )

    if not _docs:
        return "Google Docs service could not be initialized."

    text = await _docs.fetch_doc_text(doc_id)
    if not text:
        return f"Doc {doc_id} is empty or not readable."
    return (text[:800] + "\n...[truncated]") if len(text) > 800 else text
