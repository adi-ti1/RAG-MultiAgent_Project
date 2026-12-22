import os
import asyncio
from dotenv import load_dotenv

from registry import AgentRegistry
from agent.reasoner_agent import reasoner
from agent.knowledge_agent import knowledge
from agent.action_agent import action
from agent.aggregator_agent import aggregator
from agent.coordinator_agent import Coordinator

from messaging import MessageBus, CONTEXT_URI, make_envelope
from aggregation import score_candidate, dedupe_keep_best, prioritize
from agents import Runner  


SHOW_SCORES = True

load_dotenv()
if not os.getenv("OPENAI_API_KEY"):
    raise SystemExit("OPENAI_API_KEY not found in .env")
print("API key loaded\n")

registry = AgentRegistry()
registry.register(reasoner)
registry.register(knowledge)
registry.register(action)
registry.register(aggregator)

coordinator = Coordinator(registry)
bus = MessageBus(registry)

HELP = (
    
    "Type a task and press Enter. Commands: /last  /exit\n"
    
)

def _icon(name: str) -> str:
    return {"Reasoner": "🧠", "Knowledge": "📘", "Action": "⚙️"}.get(name, "🤖")

def _trim(line: str, n: int = 180) -> str:
    line = (line or "").strip().splitlines()[0]
    return (line[: n - 1] + "…") if len(line) > n else line

def print_score_table(unique, top):
    print("Candidate Scores")
    for c in unique:
        mark = "✅" if c in top else "  "
        preview = (c.content.strip().splitlines()[0])[:120]
        print(f"{mark} [{c.agent:9}] score={c.score:0.2f}  notes=({c.notes})")
        print(f"    {preview}")
    print()

async def fanout_collect(user_text: str):
    """
    1) Seed a thread (User → Coordinator) without delivering to a Coordinator agent
    2) Fan-out to Reasoner + Knowledge (+ Action if task-like)
    3) Score & prioritize replies
    4) Synthesize final with Aggregator
    5) Print compact classroom view (+ optional score table)
    """
    
    out_env = make_envelope(sender="User", recipient="Coordinator", content=user_text)
    bus.seed(out_env)
    thread_id = out_env["thread_id"]

    
    targets = ["Reasoner", "Knowledge"]
    low = user_text.strip().lower()
    if low.startswith("add task:") or low.startswith("create task:"):
        targets.append("Action")

    for t in targets:
        content = f"[thread={thread_id} ctx={CONTEXT_URI}] Task: {user_text}"
        await bus.send_pair(sender="Coordinator", recipient=t, content=content, thread_id=thread_id)

   
    thread_msgs = bus.get_thread(thread_id)
    latest_reply_by_agent = {}
    candidates = []

    for m in thread_msgs:
        sender = m.get("sender")
        recip = m.get("recipient")
        content = (m.get("content") or "").strip()
        if recip == "Coordinator" and sender in {"Reasoner", "Knowledge", "Action"} and content:
            latest_reply_by_agent[sender] = content
            candidates.append(score_candidate(sender, content))

    if not candidates:
        print(" No worker replies found to aggregate.\n")
        return

    unique = dedupe_keep_best(candidates)
    top = prioritize(unique, top_k=3)

    
    bullet_input = "\n\n".join([f"- ({c.agent}) {c.content}" for c in top])
    agg_prompt = (
        "You are given a few prioritized candidate answers produced by different agents.\n"
        "Merge them into up to 4 bullets, then add one final line 'Recommendation: ...'.\n\n"
        f"CANDIDATES:\n{bullet_input}"
    )
    agg_result = await Runner.run(registry.get("Aggregator"), agg_prompt)
    aggregated_text = (agg_result.final_output or "").strip()


    
    print(f"Task routed to → {', '.join(targets)}\n")

    for name in ["Reasoner", "Knowledge", "Action"]:
        if name in latest_reply_by_agent:
            print(f"{_icon(name)} {name}: {_trim(latest_reply_by_agent[name])}")
    print()

    if SHOW_SCORES:
        print_score_table(unique, top)

    print("Aggregated Summary:")
    print(aggregated_text if aggregated_text else "No aggregated result.")
    print("\n" + "─" * 60 + "\n")

async def main():
    print("Aggregate & Prioritize Multi-Agent Outputs")
    print("Agents:", registry.list_agents(), "\n")
    print(HELP)

    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if not text:
            continue
        if text.lower() in {"/exit", "exit", "quit"}:
            print("Exiting.")
            break
        if text.lower() in {"/last", "last"}:
            bus.print_last()
            continue

        try:
            await fanout_collect(text)
        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    asyncio.run(main())
