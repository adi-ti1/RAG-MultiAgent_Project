# a2a_flow.py
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any, Optional

from registry import AgentRegistry
from messaging import MessageBus, make_envelope
from aggregation import score_candidate, prioritize, Candidate
#from agent import Runner
from utils.runner_stub import Runner

from agent.aggregator_agent import aggregator  # your Aggregator Agent (LLM that merges)

# --- A tiny plan for teaching: 3 fixed steps ---
@dataclass
class PlanStep:
    step: int
    agent: str      # "Reasoner" | "Knowledge" | "Action"
    goal: str       # the user goal echoed through

def make_plan(user_goal: str) -> List[PlanStep]:
    """
    A super-simple, beginner-friendly plan:
    1) Reasoner: break down the goal and propose an approach
    2) Knowledge: fetch/recall facts if needed (uses kb tools)
    3) Action: attempt to act (schedule/doc notes/add task) if applicable
    """
    return [
        PlanStep(1, "Reasoner", user_goal),
        PlanStep(2, "Knowledge", user_goal),
        PlanStep(3, "Action",   user_goal),
    ]

# --- Orchestrator that runs the plan via A2A (MessageBus) and aggregates the result ---
class TaskFlow:
    def __init__(self, registry: AgentRegistry):
        self.registry = registry
        self.bus = MessageBus(registry)

    async def run(self, user_goal: str) -> Dict[str, Any]:
        plan = make_plan(user_goal)

        # Seed a "User → Coordinator" envelope to start a thread we can inspect later
        seed = make_envelope(sender="User", recipient="Coordinator", content=user_goal)
        self.bus.seed(seed)
        thread_id = seed["thread_id"]

        # Execute steps Reasoner → Knowledge → Action via the bus
        step_outputs: List[Dict[str, Any]] = []
        candidates: List[Candidate] = []

        for p in plan:
            # Coordinator sends to each worker (A2A path)
            out_env, reply_env = await self.bus.send_pair(
                sender="Coordinator",
                recipient=p.agent,
                content=f"[Task Goal]\n{p.goal}\n\n(Provide a concise useful reply.)",
                thread_id=thread_id,
            )
            text = reply_env["content"] or ""
            # Score with your aggregation heuristic
            cand = score_candidate(p.agent, text)
            candidates.append(cand)
            step_outputs.append({
                "step": p.step,
                "agent": p.agent,
                "content": text,
                "score": round(cand.score, 2),
                "notes": cand.notes,
            })

        # Dedupe + prioritize the candidates by score
        top = prioritize(candidates, top_k=3)

        # Hand the short list to your Aggregator agent to produce a final concise outcome
        # We format the candidates as a short list as per aggregator's instructions.
        lines = []
        for c in top:
            # keep it short for the aggregator prompt
            short = (c.content[:500] + "…") if len(c.content) > 500 else c.content
            lines.append(f"- {c.agent}: {short}")
        agg_prompt = "Candidates (best-first):\n" + "\n".join(lines)
        agg_result = await Runner.run(aggregator, agg_prompt)
        final_text = agg_result.final_output or "(no aggregated result)"

        # Return a structured payload for the UI
        return {
            "ok": True,
            "thread_id": thread_id,
            "plan": [{"step": s.step, "agent": s.agent, "goal": s.goal} for s in plan],
            "steps": step_outputs,     # with scores + notes
            "final": final_text,       # aggregated recommendation
        }
