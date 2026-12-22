# # messaging.py
# import uuid
# import json
# from datetime import datetime, timezone
# from typing import Dict, Any, List
# from agents import Runner
# from registry import AgentRegistry

# CONTEXT_URI = "mcp://context/session-1"

# def make_envelope(sender: str, recipient: str, content: str,
#                   context_refs: List[str] | None = None,
#                   thread_id: str | None = None) -> Dict[str, Any]:
#     return {
#         "id": str(uuid.uuid4()),
#         "type": "mcp.message",
#         "timestamp": datetime.now(timezone.utc).isoformat(),
#         "thread_id": thread_id or str(uuid.uuid4()),
#         "sender": sender,
#         "recipient": recipient,
#         "content": content,
#         "context_refs": context_refs or [CONTEXT_URI],
#     }

# class MessageBus:
#     """
#     Minimal in-process A2A bus.
#     - Stores envelopes (like an MCP transcript).
#     - Sends a message to a target agent and records the reply as a new envelope.
#     """

#     def __init__(self, registry: AgentRegistry, max_messages: int = 100):
#         self.registry = registry
#         self.max_messages = max_messages
#         self.log: List[Dict[str, Any]] = []   # list of envelopes (sent + replies)

#     def _record(self, env: Dict[str, Any]):
#         self.log.append(env)
#         if len(self.log) > self.max_messages:
#             self.log = self.log[-self.max_messages:]

#     async def send(self, sender: str, recipient: str, content: str,
#                    context_refs: List[str] | None = None,
#                    thread_id: str | None = None):
#         """Send a message envelope from one agent to another."""
#         env = make_envelope(sender, recipient, content, context_refs, thread_id)
#         self._record(env)

#         # Run recipient agent
#         agent = self.registry.get(recipient)
#         result = await Runner.run(agent, content)
#         reply = make_envelope(
#             sender=recipient,
#             recipient=sender,
#             content=result.final_output,
#             context_refs=env["context_refs"],
#             thread_id=env["thread_id"],
#         )
#         self._record(reply)
#         return reply

#     # 🆕 NEW: send_pair() — returns both outgoing + reply envelopes
#     async def send_pair(self, sender: str, recipient: str, content: str,
#                         context_refs: List[str] | None = None,
#                         thread_id: str | None = None):
#         """
#         Like send(), but returns (outgoing_env, reply_env) for advanced workflows.
#         Used in A2A and aggregation demos.
#         """
#         out_env = make_envelope(sender, recipient, content, context_refs, thread_id)
#         self._record(out_env)

#         agent = self.registry.get(recipient)
#         result = await Runner.run(agent, content)
#         reply_env = make_envelope(
#             sender=recipient,
#             recipient=sender,
#             content=result.final_output,
#             context_refs=out_env["context_refs"],
#             thread_id=out_env["thread_id"],
#         )
#         self._record(reply_env)

#         return out_env, reply_env

#     def seed(self, envelope: Dict[str, Any]) -> None:
#         """Record an initial envelope (e.g., User → Coordinator) without delivery."""
#         self._record(envelope)

#     # 🆕 NEW: get_thread() — retrieve all envelopes by thread_id
#     def get_thread(self, thread_id: str) -> List[Dict[str, Any]]:
#         """Return all envelopes from a specific conversation thread."""
#         return [m for m in self.log if m.get("thread_id") == thread_id]

#     def print_thread(self, thread_id: str):
#         """Print a thread log for teaching clarity."""
#         msgs = self.get_thread(thread_id)
#         print("\n📜 Thread Messages:")
#         for m in msgs:
#             print(f"{m['sender']} → {m['recipient']} : {m['content']}")
#         print()

#     def print_last(self):
#         """Print last few envelopes (debugging shortcut)."""
#         print("\n📬 Recent Messages:")
#         for m in self.log[-5:]:
#             print(f"{m['sender']} → {m['recipient']} : {m['content']}")
#         print()


# messaging.py
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from registry import AgentRegistry

#from agent import Runner
#from registry import AgentRegistry


# Temporary fallback Runner for messaging until full pipeline is added
class Runner:
    @staticmethod
    async def run(agent, message: str):
        """Simulate async run for demo purposes."""
        class Result:
            final_output = f"[Simulated message from {getattr(agent, 'name', 'Agent')}] → {message}"
        return Result()


CONTEXT_URI = "mcp://context/session-1"

def make_envelope(
    sender: str,
    recipient: str,
    content: str,
    context_refs: List[str] | None = None,
    thread_id: str | None = None,
) -> Dict[str, Any]:
    """Create a structured MCP-style message envelope."""
    return {
        "id": str(uuid.uuid4()),
        "type": "mcp.message",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "thread_id": thread_id or str(uuid.uuid4()),
        "sender": sender,
        "recipient": recipient,
        "content": content,
        "context_refs": context_refs or [CONTEXT_URI],
    }

class MessageBus:
    """
    Minimal in-process A2A bus.
    - Stores envelopes (like an MCP transcript).
    - Sends a message to a target agent and records the reply as a new envelope.
    """

    def __init__(self, registry: "AgentRegistry", max_messages: int = 100):
        self.registry = registry
        self.max_messages = max_messages
        self.log: List[Dict[str, Any]] = []   # sent + replies

    def _record(self, env: Dict[str, Any]) -> None:
        self.log.append(env)
        if len(self.log) > self.max_messages:
            self.log = self.log[-self.max_messages:]

    async def send(
        self,
        sender: str,
        recipient: str,
        content: str,
        context_refs: List[str] | None = None,
        thread_id: str | None = None,
    ) -> Dict[str, Any]:
        """Send a message envelope from one agent to another; return the reply envelope."""
        env = make_envelope(sender, recipient, content, context_refs, thread_id)
        self._record(env)

        # Deliver to recipient agent
        agent = self.registry.get(recipient)
        result = await Runner.run(agent, content)

        reply = make_envelope(
            sender=recipient,
            recipient=sender,
            content=result.final_output,
            context_refs=env["context_refs"],
            thread_id=env["thread_id"],
        )
        self._record(reply)
        return reply

    async def send_pair(
        self,
        sender: str,
        recipient: str,
        content: str,
        context_refs: List[str] | None = None,
        thread_id: str | None = None,
    ) -> tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Like send(), but returns (outgoing_env, reply_env) for advanced workflows.
        Used in A2A and aggregation demos.
        """
        out_env = make_envelope(sender, recipient, content, context_refs, thread_id)
        self._record(out_env)

        agent = self.registry.get(recipient)
        result = await Runner.run(agent, content)

        reply_env = make_envelope(
            sender=recipient,
            recipient=sender,
            content=result.final_output,
            context_refs=out_env["context_refs"],
            thread_id=out_env["thread_id"],
        )
        self._record(reply_env)
        return out_env, reply_env

    def seed(self, envelope: Dict[str, Any]) -> None:
        """Record an initial envelope (e.g., User → Coordinator) without delivery."""
        self._record(envelope)

    def get_thread(self, thread_id: str) -> List[Dict[str, Any]]:
        """Return all envelopes from a specific conversation thread."""
        return [m for m in self.log if m.get("thread_id") == thread_id]

    def print_thread(self, thread_id: str) -> None:
        """Print a thread log for teaching clarity."""
        msgs = self.get_thread(thread_id)
        print("\n📜 Thread Messages:")
        for m in msgs:
            print(f"{m['sender']} → {m['recipient']} : {m['content']}")
        print()

    def print_last(self, n: int = 5) -> None:
        """Print last N envelopes (debugging/classroom helper)."""
        print("\n📬 Recent Messages:")
        for m in self.log[-n:]:
            print(f"{m['sender']} → {m['recipient']} : {m['content']}")
        print()
