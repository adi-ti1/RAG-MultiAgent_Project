from dataclasses import dataclass
from typing import List, Dict

@dataclass
class Candidate:
    agent: str          
    content: str
    score: float        
    notes: str          


WEIGHTS = {
    "Reasoner": 3.00,
    "Knowledge": 2.75,
    "Action": 2.50,
}

def _len_bonus(text: str) -> float:
   
    n = max(1, len(text))
    return min(0.8, 3000 / n)

def _structure_bonus(text: str) -> float:
    
    signals = 0
    t = text or ""
    signals += t.count("1.") + t.count("2.") + t.count("3.")
    signals += t.lower().count("step")
    signals += t.count("•") + t.count("- ")
    return min(1.2, 0.2 * signals)

def score_candidate(agent: str, content: str) -> Candidate:
    base = WEIGHTS.get(agent, 1.5)
    s_len = _len_bonus(content)
    s_struct = _structure_bonus(content)
    score = base + s_len + s_struct
    notes = f"base={base:.1f} len+={s_len:.2f} struct+={s_struct:.2f}"
    return Candidate(agent=agent, content=(content or "").strip(), score=score, notes=notes)

def dedupe_keep_best(cands: List[Candidate]) -> List[Candidate]:
    """Deduplicate by case-insensitive content, keep highest score."""
    best: Dict[str, Candidate] = {}
    for c in cands:
        key = c.content.lower()
        prev = best.get(key)
        if prev is None or c.score > prev.score:
            best[key] = c
    return list(best.values())

def prioritize(cands: List[Candidate], top_k: int = 3) -> List[Candidate]:
    return sorted(cands, key=lambda c: c.score, reverse=True)[:top_k]
