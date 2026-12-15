"""Optional MBTI scoring; retained for legacy compatibility."""
from __future__ import annotations

from .preprocessing import value

MBTI_SCORES = {
    ("INTJ", "ENFP"): 100,
    ("ENFP", "INTJ"): 100,
    ("INFJ", "ENTP"): 95,
    ("ENTP", "INFJ"): 95,
}

def mbti_score(first, second) -> float:
    a = str(first or "").strip().upper()
    b = str(second or "").strip().upper()
    return float(MBTI_SCORES.get((a, b), 60))

def personality_compatibility(first, second) -> float | None:
    a, b = value(first, "mbti"), value(second, "mbti")
    if a is None or b is None or not str(a).strip() or not str(b).strip():
        return None
    return mbti_score(a, b)
