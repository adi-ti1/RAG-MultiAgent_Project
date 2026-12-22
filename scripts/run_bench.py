# # scripts/run_bench.py
# from __future__ import annotations
# import sys, os
# sys.path.append(os.path.dirname(os.path.dirname(__file__)))
# import asyncio
# import statistics as stats
# from rich import print as rprint
# from registry import AgentRegistry
# from agent.reasoner_agent import reasoner
# from agent.knowledge_agent import knowledge
# from agent.action_agent import action
# from agent.coordinator_agent import Coordinator
# from metrics.metrics import Telemetry, Stopwatch
# from metrics.e2e import E2E
# from metrics.golden import GOLDEN
# from metrics.accuracy import keyword_accuracy, fuzzy_accuracy
# from profiling.runner_instrumentation import instrument_runner

# async def run_once(coord: Coordinator, prompt: str) -> str:
#     with E2E("coordinator.handle").measure():
#         _agent, _reason, out = await coord.handle(prompt)
#     return out

# async def main():
#     # Build app
#     reg = AgentRegistry()
#     reg.register(reasoner); reg.register(knowledge); reg.register(action)
#     coord = Coordinator(registry=reg)

#     # Instrument timings
#     instrument_runner()
#     Telemetry.clear()

#     # 1) Latency runs on golden prompts
#     durations = []
#     for case in GOLDEN:
#         # run each case 3 times for a small sample
#         for _ in range(3):
#             with Stopwatch("iteration", {"prompt": case.prompt}):
#                 out = await run_once(coord, case.prompt)
#             # fetch last E2E duration
#             # (We already logged via Stopwatch. We'll compute stats later.)
#         # no-op: we rely on Telemetry events

#     # Gather E2E durations from Telemetry
#     e2e = [e.duration_ms for e in Telemetry.events() if e.name == "coordinator.handle"]
#     rprint(f"[bold cyan]E2E samples:[/bold cyan] {len(e2e)}")
#     if e2e:
#         rprint(f"p50: {stats.median(e2e):.1f} ms | p95: {stats.quantiles(e2e, n=20)[18]:.1f} ms")

#     # 2) Accuracy check (single run per golden)
#     scores = []
#     for case in GOLDEN:
#         out = await run_once(coord, case.prompt)
#         kw = keyword_accuracy(out, case)
#         fz = fuzzy_accuracy(out, case, threshold=80)
#         scores.append({"prompt": case.prompt, "keyword": kw["score"], "fuzzy": fz["score"]})

#     rprint("\n[bold green]Accuracy (1.0 means pass):[/bold green]")
#     for s in scores:
#         rprint(f"• {s['prompt']!r}  -> keyword={s['keyword']:.1f}, fuzzy={s['fuzzy']:.1f}")

#     # 3) Export raw timings for later analysis
#     Telemetry.export_csv("timings.csv")
#     rprint("\n[bold]Saved raw timings to timings.csv[/bold]")

# if __name__ == "__main__":
#     asyncio.run(main())


# scripts/run_bench.py
from __future__ import annotations
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import asyncio
import statistics as stats
from collections import defaultdict
from rich import print as rprint

from registry import AgentRegistry
from agent.reasoner_agent import reasoner
from agent.knowledge_agent import knowledge
from agent.action_agent import action
from agent.coordinator_agent import Coordinator

from metrics.metrics import Telemetry, Stopwatch
from metrics.e2e import E2E
from metrics.golden import GOLDEN
from metrics.accuracy import keyword_accuracy, fuzzy_accuracy
from profiling.runner_instrumentation import instrument_runner

async def run_once(coord: Coordinator, prompt: str) -> str:
    with E2E("coordinator.handle").measure():
        _agent, _reason, out = await coord.handle(prompt)
    return out

async def main():
    # Build app
    reg = AgentRegistry()
    reg.register(reasoner); reg.register(knowledge); reg.register(action)
    coord = Coordinator(registry=reg)

    # Instrument timings
    instrument_runner()
    Telemetry.clear()

    # Warm-up (fills HTTP pools / JITs); ignore timings
    rprint("[grey58]Warming up model once...[/grey58]")
    try:
        await run_once(coord, "quick warmup")
    except Exception as e:
        rprint(f"[yellow]Warm-up skipped: {e}[/yellow]")

    # 1) Latency runs on golden prompts (3 iterations each)
    for case in GOLDEN:
        for _ in range(3):
            with Stopwatch("iteration", {"prompt": case.prompt}):
                _ = await run_once(coord, case.prompt)

    # Gather E2E durations
    e2e = [e.duration_ms for e in Telemetry.events() if e.name == "coordinator.handle"]
    rprint(f"\n[bold cyan]E2E samples:[/bold cyan] {len(e2e)}")
    if e2e:
        p50 = stats.median(e2e)
        p95 = stats.quantiles(e2e, n=20)[18] if len(e2e) >= 20 else max(e2e)
        rprint(f"p50: {p50:.1f} ms | p95: {p95:.1f} ms")

    # Per-agent breakdown
    per_agent = defaultdict(list)
    for e in Telemetry.events():
        if e.name == "runner.run":
            agent = e.meta.get("agent", "Unknown")
            per_agent[agent].append(e.duration_ms)
    if per_agent:
        rprint("\n[bold magenta]Per-agent latency (median ms):[/bold magenta]")
        for agent, vals in per_agent.items():
            rprint(f"• {agent:9s}  {stats.median(vals):.1f} ms  (n={len(vals)})")

    # 2) Accuracy check (single run per golden)
    rprint("\n[bold green]Accuracy (1.0 means pass):[/bold green]")
    for case in GOLDEN:
        out = await run_once(coord, case.prompt)
        kw = keyword_accuracy(out, case)
        fz = fuzzy_accuracy(out, case, threshold=80)
        rprint(f"• {case.prompt!r}  -> keyword={kw['score']:.1f}, fuzzy={fz['score']:.1f}")

    # 3) Export raw timings
    Telemetry.export_csv("timings.csv")
    rprint("\n[bold]Saved raw timings to timings.csv[/bold]")

if __name__ == "__main__":
    asyncio.run(main())
