"""Purpose-specific weighting and backward-compatible legacy scoring."""
from __future__ import annotations

from .location import location_compatibility
from .personality import personality_compatibility
from .preprocessing import tokens, value
from .skill_matching import skill_compatibility
from .goal_matching import goal_similarity
from .availability import availability_compatibility

# Each purpose has weights summing to 1.0. Missing components are omitted and
# remaining weights are renormalized for profiles from the legacy CSV.
PURPOSE_WEIGHTS = {
    "legacy": {"text": .50, "personality": .30, "location": .20},
    "study_partner": {"skills": .30, "goals": .25, "availability": .25, "text": .15, "location": .05},
    "project_partner": {"skills": .40, "goals": .25, "availability": .15, "text": .15, "location": .05},
    "professional_networking": {"skills": .30, "goals": .20, "text": .20, "interests": .20, "location": .10},
    "career_interview_prep": {"skills": .30, "goals": .30, "availability": .15, "text": .20, "location": .05},
    "mentorship": {"skills": .30, "goals": .30, "availability": .15, "text": .20, "location": .05},
    "hobby_activity": {"interests": .40, "availability": .25, "goals": .10, "location": .20, "text": .05},
    "social": {"interests": .35, "availability": .20, "goals": .10, "text": .20, "location": .15},
}

def normalize_purpose(purpose) -> str:
    key = str(purpose or "legacy").strip().casefold().replace("-", "_").replace(" ", "_")
    aliases = {"study": "study_partner", "project": "project_partner", "hobby": "hobby_activity",
               "career": "career_interview_prep", "interview_prep": "career_interview_prep",
               "networking": "professional_networking", "general_social": "social"}
    key = aliases.get(key, key)
    if key not in PURPOSE_WEIGHTS:
        raise ValueError(f"Unsupported matching purpose: {purpose}")
    return key

def _jaccard_score(first, second):
    a, b = tokens(first), tokens(second)
    if not a and not b:
        return None
    union = a | b
    return 100.0 * len(a & b) / len(union) if union else 0.0

def score_components(first, second, text_score: float | None = None) -> dict[str, float | None]:
    interests = _jaccard_score(value(first, "interests"), value(second, "interests"))
    return {
        "text": text_score,
        "skills": skill_compatibility(first, second),
        "goals": goal_similarity(first, second),
        "availability": availability_compatibility(first, second),
        "interests": interests,
        "personality": personality_compatibility(first, second),
        "location": location_compatibility(first, second),
    }

def compatibility_score(components: dict[str, float | None], purpose: str = "legacy") -> float:
    weights = PURPOSE_WEIGHTS[normalize_purpose(purpose)]
    usable = [(components.get(name), weight) for name, weight in weights.items()
              if components.get(name) is not None]
    if not usable:
        return 0.0
    total_weight = sum(weight for _, weight in usable)
    return round(sum(float(score) * weight for score, weight in usable) / total_weight, 2)

def legacy_score(text_score: float, mbti_score_value: float, location_score_value: float) -> float:
    """Original 50/30/20 score, unchanged for APP.py and legacy calls."""
    return round(.50 * text_score + .30 * mbti_score_value + .20 * location_score_value, 2)
