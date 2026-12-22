# # mcp/providers_google_readonly.py
# from __future__ import annotations
# from typing import Any, Dict, List
# from datetime import datetime, timedelta, timezone

# from googleapiclient.discovery import build
# from mcp_demo.google_aath import get_credentials

# class GoogleCalendarReadOnly:
#     """List upcoming events for the next 7 days from the user's primary calendar."""
#     def __init__(self, calendar_id: str = "primary"):
#         creds = get_credentials()
#         self.service = build("calendar", "v3", credentials=creds)
#         self.calendar_id = calendar_id

#     async def list_events_next_week(self) -> List[Dict[str, Any]]:
#         now = datetime.now(timezone.utc)
#         one_week = now + timedelta(days=7)
#         events_result = self.service.events().list(
#             calendarId=self.calendar_id,
#             timeMin=now.isoformat(),
#             timeMax=one_week.isoformat(),
#             singleEvents=True,
#             orderBy="startTime",
#         ).execute()
#         return events_result.get("items", [])

# class GoogleDocsReadOnly:
#     """Read plain text out of a Google Doc."""
#     def __init__(self):
#         creds = get_credentials()
#         self.service = build("docs", "v1", credentials=creds)

#     async def fetch_doc_text(self, doc_id: str) -> str:
#         doc = self.service.documents().get(documentId=doc_id).execute()
#         content = doc.get("body", {}).get("content", [])
#         chunks: List[str] = []
#         for elem in content:
#             p = elem.get("paragraph", {})
#             for el in p.get("elements", []):
#                 if "textRun" in el:
#                     chunks.append(el["textRun"]["content"])
#         return "".join(chunks).strip()


# # mcp/providers_google.py
# # from __future__ import annotations
# # from typing import Any, Dict, List, Optional
# # from datetime import datetime, timedelta, timezone

# # from googleapiclient.discovery import build
# # from mcp_demo.google_aath import get_credentials

# # class GoogleCalendarProvider:
# #     """Find simple free 9–5 slots (your calendar) and create events."""
# #     def __init__(self, calendar_id: str = "primary"):
# #         creds = get_credentials()
# #         self.service = build("calendar", "v3", credentials=creds)
# #         self.calendar_id = calendar_id

# #     async def find_slots_first_fit(self, duration_min: int = 30, days: int = 5) -> List[Dict[str, Any]]:
# #         now = datetime.now(timezone.utc)
# #         end = now + timedelta(days=days)
# #         need = timedelta(minutes=duration_min)

# #         fb = self.service.freebusy().query(
# #             body={"timeMin": now.isoformat(), "timeMax": end.isoformat(), "items": [{"id": self.calendar_id}]}
# #         ).execute()
# #         busy = fb["calendars"][self.calendar_id].get("busy", [])

# #         day = now
# #         while day < end:
# #             start_work = day.replace(hour=9, minute=0, second=0, microsecond=0)
# #             end_work = day.replace(hour=17, minute=0, second=0, microsecond=0)
# #             if start_work < now:
# #                 start_work = now

# #             cursor = start_work
# #             for b in busy:
# #                 b_start = datetime.fromisoformat(b["start"].replace("Z","+00:00"))
# #                 b_end   = datetime.fromisoformat(b["end"].replace("Z","+00:00"))
# #                 if b_end <= cursor or b_start >= end_work:
# #                     continue
# #                 if b_start > cursor and (b_start - cursor) >= need:
# #                     return [{"start": cursor.isoformat(), "end": (cursor + need).isoformat()}]
# #                 cursor = max(cursor, b_end)

# #             if end_work - cursor >= need:
# #                 return [{"start": cursor.isoformat(), "end": (cursor + need).isoformat()}]

# #             day = (day + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
# #         return []

# #     async def create_event(self, title: str, start: str, end: str,
# #                            attendees: List[str], location: Optional[str], description: Optional[str]) -> Dict[str, Any]:
# #         event = {
# #             "summary": title,
# #             "location": location or None,
# #             "description": description or "",
# #             "start": {"dateTime": start},
# #             "end":   {"dateTime": end},
# #             "attendees": [{"email": e.strip()} for e in attendees if e.strip()],
# #         }
# #         created = self.service.events().insert(calendarId=self.calendar_id, body=event).execute()
# #         return {"id": created.get("id"), "htmlLink": created.get("htmlLink"), "summary": created.get("summary")}

# # class GoogleDocsProvider:
# #     """Fetch, create, and append Google Doc content."""
# #     def __init__(self):
# #         creds = get_credentials()
# #         self.docs = build("docs", "v1", credentials=creds)

# #     async def fetch(self, doc_id: str) -> Dict[str, Any]:
# #         doc = self.docs.documents().get(documentId=doc_id).execute()
# #         content = doc.get("body", {}).get("content", [])
# #         chunks: List[str] = []
# #         for elem in content:
# #             p = elem.get("paragraph", {})
# #             for el in p.get("elements", []):
# #                 if "textRun" in el:
# #                     chunks.append(el["textRun"]["content"])
# #         return {"id": doc_id, "markdown": "".join(chunks).strip()}

# #     async def create(self, title: str, markdown: str) -> Dict[str, Any]:
# #         created = self.docs.documents().create(body={"title": title}).execute()
# #         doc_id = created["documentId"]
# #         requests = [{"insertText": {"location": {"index": 1}, "text": markdown}}]
# #         self.docs.documents().batchUpdate(documentId=doc_id, body={"requests": requests}).execute()
# #         return {"id": doc_id, "title": title}

# #     async def append(self, doc_id: str, markdown: str) -> Dict[str, Any]:
# #         doc = self.docs.documents().get(documentId=doc_id).execute()
# #         end_index = doc.get("body", {}).get("content", [])[-1].get("endIndex", 1)
# #         requests = [{"insertText": {"location": {"index": end_index - 1}, "text": "\n" + markdown}}]
# #         self.docs.documents().batchUpdate(documentId=doc_id, body={"requests": requests}).execute()
# #         return {"id": doc_id, "appended": True}


# mcp_demo/providers_google_readonly.py

import streamlit as st
from mcp_demo.google_aath import get_credentials
from googleapiclient.discovery import build

class GoogleCalendarReadOnly:
    def __init__(self):
        # Safe credentials loader
        try:
            creds = get_credentials()
        except FileNotFoundError:
            st.warning(
                "⚠️ Google credentials not found. Calendar integration disabled.\n"
                "Add your Google OAuth credentials in `.streamlit/secrets.toml` or Streamlit Secrets."
            )
            self.service = None
            return

        self.service = build("calendar", "v3", credentials=creds)

    async def list_events_next_week(self):
        """Fetch events for next 7 days (read-only)."""
        if not self.service:
            return []

        from datetime import datetime, timedelta, timezone
        now = datetime.now(timezone.utc)
        week_ahead = now + timedelta(days=7)

        events_result = (
            self.service.events()
            .list(
                calendarId="primary",
                timeMin=now.isoformat(),
                timeMax=week_ahead.isoformat(),
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        return events_result.get("items", [])


class GoogleDocsReadOnly:
    def __init__(self):
        try:
            creds = get_credentials()
        except FileNotFoundError:
            st.warning(
                "⚠️ Google credentials not found. Docs integration disabled.\n"
                "Add your Google OAuth credentials in `.streamlit/secrets.toml` or Streamlit Secrets."
            )
            self.service = None
            return

        self.service = build("docs", "v1", credentials=creds)

    async def fetch_doc_text(self, doc_id: str):
        """Read content of a Google Doc (read-only)."""
        if not self.service:
            return "Google Docs service unavailable."

        doc = self.service.documents().get(documentId=doc_id).execute()
        content = []
        for el in doc.get("body", {}).get("content", []):
            if "paragraph" in el:
                for elem in el["paragraph"].get("elements", []):
                    text_run = elem.get("textRun", {}).get("content")
                    if text_run:
                        content.append(text_run)
        return "".joi
