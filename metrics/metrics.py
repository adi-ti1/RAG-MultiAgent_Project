# metrics/metrics.py
from __future__ import annotations
import time
import csv
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional

@dataclass
class MetricEvent:
    name: str
    duration_ms: float
    meta: Dict[str, Any]

class Stopwatch:
    """Simple synchronous stopwatch for duration measurement in ms."""
    def __init__(self, name: str, meta: Optional[Dict[str, Any]] = None):
        self.name = name
        self.meta = meta or {}
        self._start = None
        self.duration_ms = 0.0

    def __enter__(self):
        self._start = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.duration_ms = (time.perf_counter() - self._start) * 1000.0
        Telemetry.log(self.name, self.duration_ms, self.meta)

class Telemetry:
    """In-memory event sink with simple helpers."""
    _events: List[MetricEvent] = []

    @classmethod
    def log(cls, name: str, duration_ms: float, meta: Optional[Dict[str, Any]] = None):
        cls._events.append(MetricEvent(name=name, duration_ms=duration_ms, meta=meta or {}))

    @classmethod
    def events(cls) -> List[MetricEvent]:
        return list(cls._events)

    @classmethod
    def clear(cls):
        cls._events.clear()

    @classmethod
    def export_csv(cls, path: str):
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["name", "duration_ms", "meta"])
            writer.writeheader()
            for e in cls._events:
                writer.writerow({"name": e.name, "duration_ms": f"{e.duration_ms:.2f}", "meta": e.meta})
