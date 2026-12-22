# metrics/accuracy.py
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any, Tuple
from rapidfuzz import fuzz

@dataclass
class GoldenCase:
    prompt: str
    required: List[str]      # all must appear
    optional: List[str] = None  # optional keywords (bonus if present)

def keyword_accuracy(answer: str, case: GoldenCase) -> Dict[str, Any]:
    ans = (answer or "").lower()
    req_hits = all(k.lower() in ans for k in case.required)
    opt_hits = 0
    if case.optional:
        opt_hits = sum(1 for k in case.optional if k.lower() in ans)
    score = 1.0 if req_hits else 0.0
    return {"score": score, "required_ok": req_hits, "optional_hits": opt_hits}

def fuzzy_accuracy(answer: str, case: GoldenCase, threshold: int = 80) -> Dict[str, Any]:
    ans = (answer or "")
    req_hits = all(fuzz.partial_ratio(k, ans) >= threshold for k in case.required)
    opt_hits = 0
    if case.optional:
        opt_hits = sum(1 for k in case.optional if fuzz.partial_ratio(k, ans) >= threshold)
    score = 1.0 if req_hits else 0.0
    return {"score": score, "required_ok": req_hits, "optional_hits": opt_hits, "threshold": threshold}
