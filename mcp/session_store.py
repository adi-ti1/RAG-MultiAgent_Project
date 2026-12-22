import os, json
from typing import Dict, Any

DATA_DIR = "session_data"
os.makedirs(DATA_DIR, exist_ok=True)

class FileStore:
    """Stores per-session data as JSON files on disk."""
    def __init__(self):
        self.cache: Dict[str, Dict[str, Any]] = {}

    def _file_path(self, session_id: str) -> str:
        return os.path.join(DATA_DIR, f"{session_id}.json")

    def get_bucket(self, session_id: str) -> Dict[str, Any]:
        """Return a dict bucket for a given session."""
        if session_id in self.cache:
            return self.cache[session_id]

        path = self._file_path(session_id)
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    self.cache[session_id] = json.load(f)
            except Exception:
                self.cache[session_id] = {}
        else:
            self.cache[session_id] = {}
        return self.cache[session_id]

    def save_bucket(self, session_id: str, data: Dict[str, Any]):
        """Save the updated bucket to disk."""
        path = self._file_path(session_id)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        self.cache[session_id] = data


def get_session_store():
    """Returns a persistent on-disk store (works in Streamlit Cloud too)."""
    return FileStore()
