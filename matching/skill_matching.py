"""Skill overlap and reciprocal teaching/learning compatibility."""
from __future__ import annotations

from .preprocessing import tokens, value

def skill_compatibility(first, second) -> float | None:
    first_skills, second_skills = tokens(value(first, "skills")), tokens(value(second, "skills"))
    common_available = bool(first_skills or second_skills)
    scores = []
    if common_available:
        union = first_skills | second_skills
        scores.append(100.0 * len(first_skills & second_skills) / len(union) if union else 0.0)

    first_teach = tokens(value(first, "skills_to_teach"))
    first_learn = tokens(value(first, "skills_to_learn"))
    second_teach = tokens(value(second, "skills_to_teach"))
    second_learn = tokens(value(second, "skills_to_learn"))
    has_teaching_data = bool(first_teach or first_learn or second_teach or second_learn)
    if has_teaching_data:
        opportunities = (first_teach & second_learn) | (second_teach & first_learn)
        wants = first_learn | second_learn
        denominator = len(wants)
        scores.append(100.0 * len(opportunities) / denominator if denominator else 0.0)
    return sum(scores) / len(scores) if scores else None
