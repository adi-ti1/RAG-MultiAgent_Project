# tests/test_aggregation.py
from aggregation import score_candidate, prioritize

def test_score_and_prioritize():
    c1 = score_candidate("Reasoner", "1. Do X\n2. Do Y\nFinal: Z")
    c2 = score_candidate("Knowledge", "KB: nothing new")
    c3 = score_candidate("Action", "Did thing.")
    top = prioritize([c2, c3, c1], top_k=2)
    # Reasoner often wins with structure bonus
    assert len(top) == 2
    assert top[0].score >= top[1].score
