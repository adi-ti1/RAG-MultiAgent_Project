# # agents/coordinator_agent.py
# import json
# from typing import Literal
# from agents import Agent, Runner
# from registry import AgentRegistry

# # change
# from typing import Tuple
# from messaging import MessageBus

# # The router is a tiny LLM agent that only decides *which* sub-agent to use.
# _router = Agent(
#     name="Router",
#     instructions=(
#         "You are a routing assistant. "
#         "Decide which specialized agent should handle the user's message. "
#         "Choose exactly one from: Reasoner, Knowledge, Action. "
#         "Rules:\n"
#         "- If the user asks 'what is ...' or a factual Q, choose 'Knowledge'.\n"
#         "- If the user says 'add task:' or 'create task:' choose 'Action'.\n"
#         "- Otherwise choose 'Reasoner'.\n\n"
#         "Reply with JSON only: {\"agent\": \"Reasoner|Knowledge|Action\"}"
#     ),
# )

# def _safe_parse_agent(text: str) -> Literal["Reasoner", "Knowledge", "Action"]:
#     try:
#         obj = json.loads((text or "").strip())
#         choice = obj.get("agent", "")
#         if choice in {"Reasoner", "Knowledge", "Action"}:
#             return choice  # valid
#     except Exception:
#         pass
#     # Fallback heuristic if JSON parsing fails
#     t = (text or "").lower()
#     if "knowledge" in t:
#         return "Knowledge"
#     if "action" in t:
#         return "Action"
#     return "Reasoner"

# class Coordinator:
#     """Routes a user message to the right specialized agent and returns the reply."""

#     def __init__(self, registry: AgentRegistry):
#         self.registry = registry

#     async def decide_agent(self, message: str) -> str:
#         """Ask the Router agent for a choice, parse safely, and return the agent name."""
#         routed = await Runner.run(_router, f"User message: {message}")
#         return _safe_parse_agent(routed.final_output)

#     async def handle(self, message: str):
#         """Decide → delegate to chosen sub-agent → return (agent_name, final_output)."""
#         agent_name = await self.decide_agent(message)
#         agent = self.registry.get(agent_name)
#         result = await Runner.run(agent, message)
#         return agent_name, result.final_output
#     # addition
#     async def a2a_route(self, bus: MessageBus, message: str) -> Tuple[str, str, str]:
#         """
#         A2A: Ask Router which worker to use → SEND envelope to that worker via bus →
#         return (agent_name, thread_id, worker_reply).
#         """
#         agent_name, why = await self.decide_agent(message)
#         # Create a fresh thread for this routed request
#         reply = await bus.send(sender="Coordinator", recipient=agent_name, content=message)
#         thread_id = reply["thread_id"]
#         return agent_name, thread_id, reply["content"]




# agents/coordinator_agent.py
# import json
# from typing import Literal, Tuple
# #from agent import Agent, Runner
# from agent.runner import Agent, Runner

# from registry import AgentRegistry
# from messaging import MessageBus

# _router = Agent(
#     name="Router",
#     instructions=(
#         "You are a routing assistant. Decide which specialized agent should handle the user's message. "
#         "Choose exactly one from: Reasoner, Knowledge, Action.\n"
#         "Rules:\n"
#         "- If the user asks 'what is ...' or a factual question, choose 'Knowledge'.\n"
#         "- If the user says 'add task:' or 'create task:' choose 'Action'.\n"
#         "- Otherwise choose 'Reasoner'.\n\n"
#         "Reply with JSON only (no markdown/code fences):\n"
#         '{ "agent": "Reasoner|Knowledge|Action", "reason": "short explanation" }'
#         "- If the user asks about calendar, schedule, events, or reading a Google Doc, choose 'Action'.\n"
#         "- If the user asks to schedule/book a meeting or to create/append doc notes, choose 'Action'.\n"
#     ),
# )

# def _safe_parse_choice(text: str) -> Tuple[Literal["Reasoner","Knowledge","Action"], str]:
#     # default
#     choice: Literal["Reasoner","Knowledge","Action"] = "Reasoner"
#     reason = "Defaulted to Reasoner."
#     try:
#         obj = json.loads((text or "").strip())
#         agent = obj.get("agent")
#         why = obj.get("reason") or ""
#         if agent in {"Reasoner","Knowledge","Action"}:
#             return agent, (why or f"Router chose {agent}.")
#     except Exception:
#         pass
#     # heuristic fallback
#     low = (text or "").lower()
#     if "knowledge" in low:
#         return "Knowledge", "Heuristic: looked factual."
#     if "action" in low:
#         return "Action", "Heuristic: looked like a task."
#     return choice, reason

# class Coordinator:
#     """Routes a user message to the right specialized agent."""

#     def __init__(self, registry: AgentRegistry):
#         self.registry = registry

#     async def decide_agent(self, message: str) -> Tuple[str, str]:
#         """Return (agent_name, reason) ONLY."""
#         routed = await Runner.run(_router, f"User message: {message}")
#         agent_choice, why = _safe_parse_choice(routed.final_output)
#         return agent_choice, why

#     async def handle(self, message: str) -> Tuple[str, str, str]:
#         """
#         Non-bus path: decide and run directly.
#         Returns (agent_name, reason, final_output).
#         """
#         agent_name, reason = await self.decide_agent(message)
#         agent = self.registry.get(agent_name)
#         result = await Runner.run(agent, message)
#         return agent_name, reason, result.final_output

#     async def a2a_route(self, bus: MessageBus, message: str) -> Tuple[str, str, str]:
#         """
#         Bus path: decide → send envelope to worker via MessageBus.
#         Returns (agent_name, thread_id, worker_reply).
#         """
#         agent_name, _reason = await self.decide_agent(message)  # exactly two values
#         reply_env = await bus.send(sender="Coordinator", recipient=agent_name, content=message)
#         return agent_name, reply_env["thread_id"], reply_env["content"]





# agent/coordinator_agent.py
import json
# from typing import Literal, Tuple
# #from registry import AgentRegistry
# from messaging import MessageBus

from typing import Literal, Tuple, TYPE_CHECKING
from messaging import MessageBus

if TYPE_CHECKING:
    from registry import AgentRegistry


# -------------------------------------------------------------------
# Temporary fallback implementations for missing Agent and Runner
# -------------------------------------------------------------------

# class Agent:
#     """Minimal placeholder for an agent instance (no real logic)."""
#     def __init__(self, name: str, instructions: str = ""):
#         self.name = name
#         self.instructions = instructions


class Agent:
    """Minimal placeholder for an agent instance with optional tools."""
    def __init__(self, name: str, instructions: str = "", tools: list = None):
        self.name = name
        self.instructions = instructions
        self.tools = tools or []


class Runner:
    """Runner that calls the Google Gemini API with optional function calling."""
    @staticmethod
    async def run(agent: Agent, message: str):
        import os
        import asyncio
        import inspect
        import requests

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            try:
                import streamlit as st
                if hasattr(st, "secrets"):
                    api_key = st.secrets.get("GEMINI_API_KEY")
            except Exception:
                pass

        if not api_key:
            class ErrorResult:
                final_output = "⚠️ GEMINI_API_KEY not found. Add it to `.streamlit/secrets.toml`."
            return ErrorResult()

        tool_map = {}
        func_decls = []
        for fn in getattr(agent, "tools", []) or []:
            if hasattr(fn, "name") and hasattr(fn, "on_invoke_tool"):
                name = fn.name
                tool_map[name] = fn
                schema = getattr(fn, "params_json_schema", {}) or {}
                props = schema.get("properties", {})
                required = schema.get("required", [])
                func_decls.append({
                    "name": name,
                    "description": (getattr(fn, "description", "") or name).strip(),
                    "parameters": {
                        "type": "OBJECT",
                        "properties": props,
                        "required": required,
                    },
                })
                continue

            name = getattr(fn, "__name__", None)
            if not name:
                continue
            tool_map[name] = fn
            sig = inspect.signature(fn)
            props = {}
            required = []
            for param_name, param in sig.parameters.items():
                ann = str(param.annotation)
                if "int" in ann:
                    schema = {"type": "INTEGER"}
                elif "bool" in ann:
                    schema = {"type": "BOOLEAN"}
                elif "List" in ann or "list" in ann:
                    schema = {"type": "ARRAY", "items": {"type": "STRING"}}
                else:
                    schema = {"type": "STRING"}
                props[param_name] = schema
                if param.default is inspect.Parameter.empty:
                    required.append(param_name)
            func_decls.append({
                "name": name,
                "description": (inspect.getdoc(fn) or name).strip(),
                "parameters": {
                    "type": "OBJECT",
                    "properties": props,
                    "required": required,
                },
            })

        contents = [{"role": "user", "parts": [{"text": message}]}]
        payload = {
            "contents": contents,
            "generationConfig": {"maxOutputTokens": 2048},
        }
        if getattr(agent, "instructions", None) or func_decls:
            sys_text = getattr(agent, "instructions", "") or ""
            if func_decls:
                sys_text = (sys_text + "\n\nYou have access to the provided tools. Always call the appropriate tool to perform requested actions instead of saying you cannot access external services.").strip()
            payload["systemInstruction"] = {"parts": [{"text": sys_text}]}
        if func_decls:
            payload["tools"] = [{"functionDeclarations": func_decls}]
            payload["toolConfig"] = {"functionCallingConfig": {"mode": "AUTO"}}

        def _post_gemini(body: dict) -> dict:
            resp = requests.post(
                "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-lite-latest:generateContent",
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": api_key,
                },
                json=body,
                timeout=120,
            )
            if not resp.ok:
                raise RuntimeError(f"Gemini API {resp.status_code}: {resp.text}")
            return resp.json()

        data = await asyncio.to_thread(_post_gemini, payload)
        parts = data["candidates"][0]["content"].get("parts", [])

        # Handle tool/function calls if Gemini requested any
        fn_calls = [p["functionCall"] for p in parts if "functionCall" in p]
        if fn_calls:
            contents.append({"role": "model", "parts": parts})
            fn_responses = []
            for call in fn_calls:
                fn_name = call["name"]
                fn_args = call.get("args", {})
                fn = tool_map.get(fn_name)
                if fn:
                    try:
                        if hasattr(fn, "on_invoke_tool"):
                            import json
                            res = await fn.on_invoke_tool(None, json.dumps(fn_args))
                        else:
                            res = await fn(**fn_args) if inspect.iscoroutinefunction(fn) else fn(**fn_args)
                    except Exception as e:
                        res = {"ok": False, "error": str(e)}
                else:
                    res = {"ok": False, "error": f"Unknown tool: {fn_name}"}
                fn_responses.append({
                    "functionResponse": {
                        "name": fn_name,
                        "response": {"result": res},
                    }
                })
            contents.append({"role": "user", "parts": fn_responses})
            payload.pop("toolConfig", None)
            data = await asyncio.to_thread(_post_gemini, payload)
            parts = data["candidates"][0]["content"].get("parts", [])

        output = "".join(p.get("text", "") for p in parts)

        if not output.strip():
            fallback_payload = {
                "contents": [{"role": "user", "parts": [{"text": message}]}],
                "generationConfig": {"maxOutputTokens": 2048},
            }
            if getattr(agent, "instructions", None):
                fallback_payload["systemInstruction"] = {"parts": [{"text": agent.instructions}]}
            data = await asyncio.to_thread(_post_gemini, fallback_payload)
            parts = data["candidates"][0]["content"].get("parts", [])
            output = "".join(p.get("text", "") for p in parts)

        class Result:
            final_output = output
        return Result()

# -------------------------------------------------------------------
# Router setup (uses a small LLM-like rule system)
# -------------------------------------------------------------------

_router = Agent(
    name="Router",
    instructions=(
        "You are a routing assistant. Decide which specialized agent should handle the user's message. "
        "Choose exactly one from: Reasoner, Knowledge, Action.\n"
        "Rules:\n"
        "- If the user asks 'what is ...' or a factual question, choose 'Knowledge'.\n"
        "- If the user says 'add task:' or 'create task:' choose 'Action'.\n"
        "- Otherwise choose 'Reasoner'.\n\n"
        "Reply with JSON only (no markdown/code fences):\n"
        '{ \"agent\": \"Reasoner|Knowledge|Action\", \"reason\": \"short explanation\" }'
    ),
)

# -------------------------------------------------------------------
# Helper to safely parse the router's output
# -------------------------------------------------------------------

def _safe_parse_choice(text: str) -> Tuple[Literal["Reasoner","Knowledge","Action"], str]:
    choice: Literal["Reasoner","Knowledge","Action"] = "Reasoner"
    reason = "Defaulted to Reasoner."
    try:
        obj = json.loads((text or "").strip())
        agent = obj.get("agent")
        why = obj.get("reason") or ""
        if agent in {"Reasoner","Knowledge","Action"}:
            return agent, (why or f"Router chose {agent}.")
    except Exception:
        pass
    # fallback
    low = (text or "").lower()
    if "knowledge" in low:
        return "Knowledge", "Heuristic: looked factual."
    if "action" in low:
        return "Action", "Heuristic: looked like a task."
    return choice, reason

# -------------------------------------------------------------------
# Coordinator: routes the message to the right agent
# -------------------------------------------------------------------

class Coordinator:
    """Routes a user message to the right specialized agent."""

    def __init__(self, registry: "AgentRegistry"):
        self.registry = registry

    async def decide_agent(self, message: str) -> Tuple[str, str]:
        """Return (agent_name, reason)."""
        routed = await Runner.run(_router, f"User message: {message}")
        agent_choice, why = _safe_parse_choice(routed.final_output)
        return agent_choice, why

    async def handle(self, message: str) -> Tuple[str, str, str]:
        """
        Non-bus path: decide and run directly.
        Returns (agent_name, reason, final_output).
        """
        agent_name, reason = await self.decide_agent(message)
        target_agent = self.registry.get(agent_name) if self.registry else None
        if target_agent is None:
            target_agent = Agent(agent_name)
        result = await Runner.run(target_agent, message)
        return agent_name, reason, result.final_output

    async def a2a_route(self, bus: MessageBus, message: str) -> Tuple[str, str, str]:
        """
        Bus path: decide → send envelope to worker via MessageBus.
        Returns (agent_name, thread_id, worker_reply).
        """
        agent_name, _reason = await self.decide_agent(message)
        reply_env = await bus.send(sender="Coordinator", recipient=agent_name, content=message)
        return agent_name, reply_env["thread_id"], reply_env["content"]
