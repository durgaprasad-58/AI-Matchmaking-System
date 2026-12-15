"""Goal and matching-purpose similarity."""
from __future__ import annotations

from .preprocessing import tokens, value

def goal_similarity(first, second) -> float | None:
    scores = []
    first_goals, second_goals = tokens(value(first, "goals")), tokens(value(second, "goals"))
    if first_goals or second_goals:
        union = first_goals | second_goals
        scores.append(100.0 * len(first_goals & second_goals) / len(union) if union else 0.0)
    first_purposes = tokens(value(first, "purposes"))
    second_purposes = tokens(value(second, "purposes"))
    if first_purposes or second_purposes:
        union = first_purposes | second_purposes
        scores.append(100.0 * len(first_purposes & second_purposes) / len(union) if union else 0.0)
    return sum(scores) / len(scores) if scores else None
