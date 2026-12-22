# mcp/providers_google.py
from __future__ import annotations
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta, timezone

from googleapiclient.discovery import build
from mcp_demo.google_aath import get_credentials

class GoogleCalendarProvider:
    """Find simple free 9–5 slots (your calendar) and create events."""
    def __init__(self, calendar_id: str = "primary"):
        creds = get_credentials()
        self.service = build("calendar", "v3", credentials=creds)
        self.calendar_id = calendar_id

    async def find_slots_first_fit(self, duration_min: int = 30, days: int = 5) -> List[Dict[str, Any]]:
        now = datetime.now(timezone.utc)
        end = now + timedelta(days=days)
        need = timedelta(minutes=duration_min)

        fb = self.service.freebusy().query(
            body={"timeMin": now.isoformat(), "timeMax": end.isoformat(), "items": [{"id": self.calendar_id}]}
        ).execute()
        busy = fb["calendars"][self.calendar_id].get("busy", [])

        day = now
        while day < end:
            start_work = day.replace(hour=9, minute=0, second=0, microsecond=0)
            end_work = day.replace(hour=17, minute=0, second=0, microsecond=0)
            if start_work < now:
                start_work = now

            cursor = start_work
            for b in busy:
                b_start = datetime.fromisoformat(b["start"].replace("Z","+00:00"))
                b_end   = datetime.fromisoformat(b["end"].replace("Z","+00:00"))
                if b_end <= cursor or b_start >= end_work:
                    continue
                if b_start > cursor and (b_start - cursor) >= need:
                    return [{"start": cursor.isoformat(), "end": (cursor + need).isoformat()}]
                cursor = max(cursor, b_end)

            if end_work - cursor >= need:
                return [{"start": cursor.isoformat(), "end": (cursor + need).isoformat()}]

            day = (day + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        return []

    async def create_event(self, title: str, start: str, end: str,
                           attendees: List[str], location: Optional[str], description: Optional[str]) -> Dict[str, Any]:
        event = {
            "summary": title,
            "location": location or None,
            "description": description or "",
            "start": {"dateTime": start},
            "end":   {"dateTime": end},
            "attendees": [{"email": e.strip()} for e in attendees if e.strip()],
        }
        created = self.service.events().insert(calendarId=self.calendar_id, body=event).execute()
        return {"id": created.get("id"), "htmlLink": created.get("htmlLink"), "summary": created.get("summary")}

class GoogleDocsProvider:
    """Fetch, create, and append Google Doc content."""
    def __init__(self):
        creds = get_credentials()
        self.docs = build("docs", "v1", credentials=creds)

    async def fetch(self, doc_id: str) -> Dict[str, Any]:
        doc = self.docs.documents().get(documentId=doc_id).execute()
        content = doc.get("body", {}).get("content", [])
        chunks: List[str] = []
        for elem in content:
            p = elem.get("paragraph", {})
            for el in p.get("elements", []):
                if "textRun" in el:
                    chunks.append(el["textRun"]["content"])
        return {"id": doc_id, "markdown": "".join(chunks).strip()}

    async def create(self, title: str, markdown: str) -> Dict[str, Any]:
        created = self.docs.documents().create(body={"title": title}).execute()
        doc_id = created["documentId"]
        requests = [{"insertText": {"location": {"index": 1}, "text": markdown}}]
        self.docs.documents().batchUpdate(documentId=doc_id, body={"requests": requests}).execute()
        return {"id": doc_id, "title": title}

    async def append(self, doc_id: str, markdown: str) -> Dict[str, Any]:
        doc = self.docs.documents().get(documentId=doc_id).execute()
        end_index = doc.get("body", {}).get("content", [])[-1].get("endIndex", 1)
        requests = [{"insertText": {"location": {"index": end_index - 1}, "text": "\n" + markdown}}]
        self.docs.documents().batchUpdate(documentId=doc_id, body={"requests": requests}).execute()
        return {"id": doc_id, "appended": True}


class GmailProvider:
    def __init__(self):
        creds = get_credentials()
        self.service = build("gmail", "v1", credentials=creds)

    async def send_email(self, to: str, subject: str, body: str) -> dict:
        import base64
        from email.message import EmailMessage

        msg = EmailMessage()
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")
        sent = self.service.users().messages().send(userId="me", body={"raw": raw}).execute()
        return {"ok": True, "id": sent.get("id"), "to": to, "subject": subject}
