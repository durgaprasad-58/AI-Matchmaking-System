"""Modular recommendation engine with legacy-compatible helpers."""
from .recommendation import RecommendationEngine
from .scoring import PURPOSE_WEIGHTS, compatibility_score, score_components

__all__ = ["RecommendationEngine", "PURPOSE_WEIGHTS", "compatibility_score", "score_components"]
