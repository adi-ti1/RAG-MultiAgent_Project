import os
import uuid
import json
import asyncio
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AgentKit — Multi-Agent Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

from registry import AgentRegistry
from agent.coordinator_agent import Coordinator
from agent.reasoner_agent import reasoner
from agent.knowledge_agent import knowledge
from agent.action_agent import action
from mcp.session_store import get_session_store


def get_session_id() -> str:
    """Use ?sid=... in URL to separate sessions."""
    qp = st.query_params
    if "sid" in qp and qp["sid"]:
        return str(qp["sid"])

    if "sid" not in st.session_state:
        st.session_state["sid"] = str(uuid.uuid4())
        st.query_params["sid"] = st.session_state["sid"]
    return st.session_state["sid"]


def require(var_name: str) -> str:
    val = os.getenv(var_name) or (st.secrets.get(var_name) if hasattr(st, "secrets") else None)
    if not val:
        st.error(f"Missing secret: {var_name}. Add it in `.env` or `.streamlit/secrets.toml`.")
        st.stop()
    return val


OPENAI_API_KEY = require("OPENAI_API_KEY")
MASKED_KEY = f"{OPENAI_API_KEY[:4]}...{OPENAI_API_KEY[-4:]}"

STORE = get_session_store()
SESSION_ID = get_session_id()
BUCKET = STORE.get_bucket(SESSION_ID)


def _build_registry() -> AgentRegistry:
    reg = AgentRegistry()
    reg.register(reasoner)
    reg.register(knowledge)
    reg.register(action)
    return reg


def _build_coordinator(registry: AgentRegistry) -> Coordinator:
    return Coordinator(registry=registry)


if "registry" not in st.session_state:
    st.session_state["registry"] = _build_registry()
if "coordinator" not in st.session_state:
    st.session_state["coordinator"] = _build_coordinator(st.session_state["registry"])
if "chat" not in st.session_state:
    st.session_state["chat"] = BUCKET.get("chat", [])
if "show_routing" not in st.session_state:
    st.session_state["show_routing"] = True


async def _handle_user_message(message: str) -> tuple[str, str, str]:
    coord = st.session_state["coordinator"]
    return await coord.handle(message)


def app_handle_user_input(message: str) -> tuple[str, str, str]:
    try:
        return asyncio.run(_handle_user_message(message))
    except RuntimeError:
        loop = asyncio.new_event_loop()
        try:
            return loop.run_until_complete(_handle_user_message(message))
        finally:
            loop.close()


def _send_message(prompt: str) -> None:
    st.session_state.chat.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.status("Routing request…", expanded=False) as status:
            try:
                agent_name, reason, final_output = app_handle_user_input(prompt)
                status.update(label=f"Handled by `{agent_name}`", state="complete", expanded=False)
                if st.session_state.get("show_routing", True):
                    reply = f"🧭 **Routed to `{agent_name}`** — *{reason}*\n\n{final_output or '(no output)'}"
                else:
                    reply = final_output or "(no output)"
            except Exception as e:
                status.update(label="Error processing request", state="error", expanded=True)
                reply = f"⚠️ Error while processing your request:\n\n```\n{e}\n```"
        st.markdown(reply)

    st.session_state.chat.append({"role": "assistant", "content": reply})
    BUCKET["chat"] = st.session_state.chat
    STORE.save_bucket(SESSION_ID, BUCKET)


def _validate_imported_chat(data: object) -> list[dict[str, str]] | None:
    if not isinstance(data, dict) or not isinstance(data.get("chat"), list):
        return None
    allowed_roles = {"user", "assistant"}
    valid = []
    for item in data["chat"]:
        if (
            isinstance(item, dict)
            and item.get("role") in allowed_roles
            and isinstance(item.get("content"), str)
        ):
            valid.append({"role": item["role"], "content": item["content"]})
        else:
            return None
    return valid


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🤖 AgentKit")
    st.caption("Multi-Agent Cloud Assistant")
    st.success("External tools loaded", icon="✅")

    st.divider()
    st.subheader("🗂️ Session Tools")
    st.caption(f"Session: `{SESSION_ID[:8]}...`")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🆕 New", use_container_width=True):
            new_id = str(uuid.uuid4())
            st.query_params["sid"] = new_id
            st.session_state["sid"] = new_id
            st.session_state["chat"] = []
            st.rerun()
    with col2:
        with st.popover("🗑️ Clear", use_container_width=True):
            st.write("Clear all messages in this session?")
            if st.button("Confirm Clear", type="primary", use_container_width=True):
                st.session_state.chat = []
                BUCKET["chat"] = []
                STORE.save_bucket(SESSION_ID, BUCKET)
                st.rerun()

    with st.expander("💾 Backup & Restore"):
        st.caption("⚠️ Exports may include private calendar or email details.")
        payload = json.dumps(
            {"sid": SESSION_ID, "chat": st.session_state.chat},
            indent=2,
            ensure_ascii=False,
        )
        st.download_button(
            "⬇️ Export Chat (JSON)",
            payload,
            file_name=f"chat_{SESSION_ID[:8]}.json",
            mime="application/json",
            use_container_width=True,
        )

        uploaded = st.file_uploader("⬆️ Import chat.json", type=["json"])
        if uploaded:
            if uploaded.size > 2 * 1024 * 1024:
                st.error("File too large (max 2 MB).")
            else:
                try:
                    data = json.loads(uploaded.read().decode("utf-8"))
                    validated = _validate_imported_chat(data)
                    if validated is None:
                        st.error("Invalid format: expected `{\"chat\": [{\"role\": \"user\"|\"assistant\", \"content\": ...}]}`.")
                    else:
                        st.caption(f"Preview: {len(validated)} messages")
                        mode = st.radio(
                            "Restore into",
                            ["New session (recommended)", "Replace current"],
                            horizontal=True,
                        )
                        if st.button("Apply Import", type="primary", use_container_width=True):
                            if mode.startswith("New"):
                                new_id = str(uuid.uuid4())
                                st.query_params["sid"] = new_id
                                st.session_state["sid"] = new_id
                                new_bucket = STORE.get_bucket(new_id)
                                new_bucket["chat"] = validated
                                STORE.save_bucket(new_id, new_bucket)
                            else:
                                BUCKET["chat"] = validated
                                STORE.save_bucket(SESSION_ID, BUCKET)
                            st.session_state.chat = validated
                            st.success("Chat imported!")
                            st.rerun()
                except Exception as e:
                    st.error(f"Import failed: {e}")

    with st.expander("📊 Session History"):
        total_msgs = len(st.session_state.chat)
        user_msgs = sum(1 for m in st.session_state.chat if m["role"] == "user")
        assistant_msgs = sum(1 for m in st.session_state.chat if m["role"] == "assistant")
        m1, m2 = st.columns(2)
        m1.metric("Total", total_msgs)
        m2.metric("Turns", f"{user_msgs} / {assistant_msgs}")
        st.json(st.session_state.chat)

    with st.expander("⚙️ Settings"):
        st.session_state["show_routing"] = st.toggle(
            "Show agent routing info",
            value=st.session_state["show_routing"],
            help="Display which agent handled your request and why.",
        )
        st.caption(f"OpenAI Key: `{MASKED_KEY}`")
        st.caption(f"Session ID: `{SESSION_ID}`")


# ── Main Header & 2-Tab Navigation ───────────────────────────────────────────
st.title("🤖 AgentKit: Multi-Agent Assistant")
st.caption(f"Session `{SESSION_ID[:8]}...`  •  OpenAI Key `{MASKED_KEY}`")

tab_chat, tab_agents = st.tabs(["💬 Chat", "🧠 Agents & Routing"])

with tab_chat:
    if not st.session_state.chat:
        st.info("👋 Ask a question below or pick a starter prompt:")
        q1, q2, q3 = st.columns(3)
        with q1:
            if st.button("🧩 Plan a 3-step roadmap", use_container_width=True):
                _send_message("Help me plan a 3-step project roadmap for launching a web app.")
        with q2:
            if st.button("📚 Explain multi-agent routing", use_container_width=True):
                _send_message("Explain how multi-agent routing works in simple terms.")
        with q3:
            if st.button("📅 Calendar & Docs tools", use_container_width=True):
                _send_message("What tools do you have to help with my schedule and notes?")

    for m in st.session_state.chat:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

with tab_agents:
    st.subheader("Registered Agents")
    st.write("The coordinator automatically routes each prompt to the best-suited agent:")

    agents_info = [
        ("🧠 Reasoner Agent", "reasoner", "Handles multi-step reasoning, planning, and structured problem solving."),
        ("📚 Knowledge Agent", "knowledge", "Answers general knowledge, explanations, and conceptual questions."),
        ("⚡ Action Agent", "action", "Executes external tools such as Google Calendar scheduling and Google Docs notes."),
    ]
    cols = st.columns(3)
    for col, (title, key, desc) in zip(cols, agents_info):
        with col:
            with st.container(border=True):
                st.markdown(f"### {title}")
                st.caption(f"ID: `{key}`")
                st.write(desc)

# Pinned chat input outside tabs
user_msg = st.chat_input("Type your message…")
if user_msg:
    _send_message(user_msg)
