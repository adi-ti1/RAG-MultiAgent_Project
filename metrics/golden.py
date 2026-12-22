# metrics/golden.py
from metrics.accuracy import GoldenCase

GOLDEN = [
    GoldenCase(
        prompt="what is RAG?",
        required=["retrieval", "generation"],   # expect both concepts mentioned
        optional=["augment", "knowledge", "documents"],
    ),
    GoldenCase(
        prompt="break down steps to schedule a meeting",
        required=["step"],          # expect structured steps and calendar reference
        optional=["calendar", "time", "invite", "duration"],
    ),
]
