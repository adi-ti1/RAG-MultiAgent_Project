# tests/test_doc_notes.py
import pytest
# from tools.automation_tools import doc_notes
# from tools.automation_tools import doc_notes_impl as doc_notes

from tools.automation_tools import doc_notes_impl as doc_notes



@pytest.mark.asyncio
async def test_doc_notes_create(fake_docs_provider, fake_reasoner_summarizer):
    res = await doc_notes(doc_id="src123", new_title="Sprint Notes")
    assert res["ok"] is True
    assert "created_id" in res
    assert "summary" in res and "Takeaway:" in res["summary"]

@pytest.mark.asyncio
async def test_doc_notes_append_only_user_notes(fake_docs_provider, monkeypatch):
    # Turn off auto summarize by monkeypatching the function signature if you added that param,
    # otherwise just call with the default and supply user notes in the natural-language way in UI.
    import tools.automation_tools as auto

    async def _sum(text: str) -> str:
        return ""  # pretend no summary
    monkeypatch.setattr(auto, "summarize_via_reasoner", _sum)

    # If your doc_notes signature includes user_notes/auto_summarize:
    res = await doc_notes(doc_id="src123", new_title=None, user_notes="My bullets", auto_summarize=False)
    assert res["ok"] is True
    assert res["appended"] is True
