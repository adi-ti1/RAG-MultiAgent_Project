# # mcp/google_auth.py
# from __future__ import annotations
# import pathlib
# from typing import Sequence
# from google.oauth2.credentials import Credentials
# from google_auth_oauthlib.flow import InstalledAppFlow
# from google.auth.transport.requests import Request


# # mcp/google_auth.py
# SCOPES = [
#     "https://www.googleapis.com/auth/calendar.events",  # write calendar events
#     "https://www.googleapis.com/auth/documents",        # write docs
# ]


# def get_credentials(
#     client_secret_file: str = "google_client_secret.json",
#     token_file: str = "token.json",
#     scopes: Sequence[str] = SCOPES,
# ) -> Credentials:
#     """On first run, opens a browser for Google sign-in and saves token.json."""
#     creds = None
#     token_path = pathlib.Path(token_file)
#     if token_path.exists():
#         creds = Credentials.from_authorized_user_file(str(token_path), scopes)
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file(client_secret_file, scopes=scopes)
#             creds = flow.run_local_server(port=0)
#         token_path.write_text(creds.to_json())
#     return creds



# mcp/google_aath.py
# from __future__ import annotations
# import os
# import json
# import pathlib
# import tempfile
# from typing import Sequence, Optional
# from google.oauth2.credentials import Credentials
# from google_auth_oauthlib.flow import InstalledAppFlow
# from google.auth.transport.requests import Request

# try:
#     import streamlit as st
# except ImportError:
#     st = None  # Safe import for non-Streamlit environments


# # ---------------------------------------------------------------------
# # Google API scopes (read/write for Calendar & Docs)
# # ---------------------------------------------------------------------
# SCOPES = [
#     "https://www.googleapis.com/auth/calendar.events",
#     "https://www.googleapis.com/auth/documents",
# ]


# def get_credentials(
#     client_secret_file: str = "google_client_secret.json",
#     token_file: str = "token.json",
#     scopes: Sequence[str] = SCOPES,
# ) -> Credentials:
#     """
#     Load or create Google OAuth credentials.

#     Works both locally (with a local file) and on Streamlit Cloud
#     (using Streamlit Secrets for secure credential storage).
#     """
#     creds: Optional[Credentials] = None
#     token_path = pathlib.Path(token_file)

#     # -----------------------------------------------------------------
#     # 1. Load existing token if available
#     # -----------------------------------------------------------------
#     if token_path.exists():
#         try:
#             creds = Credentials.from_authorized_user_file(str(token_path), scopes)
#         except Exception as e:
#             print(f"[Warning] Failed to load existing token.json: {e}")

#     # -----------------------------------------------------------------
#     # 2. If no valid creds, refresh or start new flow
#     # -----------------------------------------------------------------
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())

#         else:
#             # ---------------------------------------------------------
#             # Load credentials JSON from Streamlit Secrets if available
#             # ---------------------------------------------------------
#             creds_json = None
#             if st and hasattr(st, "secrets") and "google" in st.secrets:



# mcp_demo/google_aath.py
from __future__ import annotations
import os, json, pathlib, tempfile
from typing import Sequence, Optional
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

try:
    import streamlit as st
except ImportError:
    st = None  # Safe import for non-Streamlit environments

SCOPES = [
    "https://www.googleapis.com/auth/calendar.events",
    "https://www.googleapis.com/auth/documents",
]

# def get_credentials(
#     client_secret_file: str = "google_client_secret.json",
#     token_file: str = "token.json",
#     scopes: Sequence[str] = SCOPES,
# ) -> Credentials:
#     """Load or create Google OAuth credentials (works both locally and in Streamlit Cloud)."""
#     creds: Optional[Credentials] = None
#     token_path = pathlib.Path(token_file)

#     # 1️⃣ Load existing token if available
#     if token_path.exists():
#         try:
#             creds = Credentials.from_authorized_user_file(str(token_path), scopes)
#         except Exception as e:
#             print(f"[Warning] Could not load existing token.json: {e}")

#     # 2️⃣ If credentials invalid, refresh or create new
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             creds_json = None

#             # ✅ Try to load from Streamlit Secrets
#             if st and hasattr(st, "secrets") and "google" in st.secrets:
#                 google_section = st.secrets["google"]
#                 creds_json = google_section.get("client_secret")

#             if creds_json:
#                 # Write to temporary file for OAuth flow
#                 with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as tmp:
#                     tmp.write(creds_json.encode("utf-8"))
#                     tmp_path = tmp.name
#                 flow = InstalledAppFlow.from_client_secrets_file(tmp_path, scopes=scopes)

#             elif os.path.exists(client_secret_file):
#                 # Fallback to local file (for local dev only)
#                 flow = InstalledAppFlow.from_client_secrets_file(client_secret_file, scopes=scopes)
#             else:
#                 raise FileNotFoundError(
#                     "❌ Google OAuth credentials not found.\n\n"
#                     "To fix:\n"
#                     "- Add `.streamlit/secrets.toml` with [google].client_secret JSON.\n"
#                     "- Or place 'google_client_secret.json' in project root."
#                 )

#             creds = flow.run_local_server(port=0)
#             try:
#                 token_path.write_text(creds.to_json())
#             except Exception:
#                 pass  # ignore write errors on Streamlit Cloud

#     return creds



# def get_credentials(
#     client_secret_file: str = "google_client_secret.json",
#     token_file: str = "token.json",
#     scopes: Sequence[str] = SCOPES,
# ) -> Credentials:
#     """Load or create Google OAuth credentials safely (supports headless Streamlit Cloud)."""
#     import sys
#     creds: Optional[Credentials] = None
#     token_path = pathlib.Path(token_file)

#     # 1️⃣ Try to load existing token
#     if token_path.exists():
#         try:
#             creds = Credentials.from_authorized_user_file(str(token_path), scopes)
#         except Exception as e:
#             print(f"[Warning] Could not load token.json: {e}")

#     # 2️⃣ Refresh or recreate if invalid
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             creds_json = None

#             # ✅ Load credentials JSON from Streamlit Secrets if available
#             if st and hasattr(st, "secrets") and "google" in st.secrets:
#                 google_section = st.secrets["google"]
#                 creds_json = google_section.get("client_secret")

#             if creds_json:
#                 with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as tmp:
#                     tmp.write(creds_json.encode("utf-8"))
#                     tmp_path = tmp.name
#                 flow = InstalledAppFlow.from_client_secrets_file(tmp_path, scopes=scopes)
#             elif os.path.exists(client_secret_file):
#                 flow = InstalledAppFlow.from_client_secrets_file(client_secret_file, scopes=scopes)
#             else:
#                 raise FileNotFoundError(
#                     "Google OAuth credentials not found. Add [google].client_secret in Streamlit Secrets "
#                     "or include google_client_secret.json locally."
#                 )

#             # 3️⃣ Headless safe authentication
#             if "streamlit" in sys.modules or os.getenv("STREAMLIT_RUNTIME"):
#                 # Headless environment: no browser available
#                 print("[Info] Headless mode detected – running console OAuth flow.")
#                 creds = flow.run_console()
#             else:
#                 creds = flow.run_local_server(port=0)

#             try:
#                 token_path.write_text(creds.to_json())
#             except Exception:
#                 pass  # Ignore write errors in cloud

#     return creds


def get_credentials(
    client_secret_file: str = "google_client_secret.json",
    token_file: str = "token.json",
    scopes: Sequence[str] = SCOPES,
) -> Credentials:
    """
    Load or create Google OAuth credentials safely.
    Works in local dev (browser flow) and in headless Streamlit Cloud (no browser).
    """
    import sys
    creds: Optional[Credentials] = None
    token_path = pathlib.Path(token_file)

    # 1️⃣ Try to load existing token
    if token_path.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(token_path), scopes)
        except Exception as e:
            print(f"[Warning] Could not load token.json: {e}")

    # 2️⃣ Refresh or create new creds if invalid
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            creds_json = None

            # ✅ Load client secret from Streamlit Secrets if available
            if st and hasattr(st, "secrets") and "google" in st.secrets:
                google_section = st.secrets["google"]
                creds_json = google_section.get("client_secret")

            if creds_json:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as tmp:
                    tmp.write(creds_json.encode("utf-8"))
                    tmp_path = tmp.name
                flow = InstalledAppFlow.from_client_secrets_file(tmp_path, scopes=scopes)
            elif os.path.exists(client_secret_file):
                flow = InstalledAppFlow.from_client_secrets_file(client_secret_file, scopes=scopes)
            else:
                raise FileNotFoundError(
                    "Google OAuth credentials not found. Add [google].client_secret in Streamlit Secrets "
                    "or include google_client_secret.json locally."
                )

            # 3️⃣ Handle headless environment safely
            headless = "streamlit" in sys.modules or os.getenv("STREAMLIT_RUNTIME")
            if headless:
                print("[Info] Headless mode detected – skipping interactive OAuth.")
                # Do not attempt any OAuth flow; just return None creds
                return None
            else:
                # Normal local interactive login
                creds = flow.run_local_server(port=0)

            # Save token locally if possible
            try:
                token_path.write_text(creds.to_json())
            except Exception:
                pass

    return creds
