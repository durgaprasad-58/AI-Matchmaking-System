"""Stable ranking helpers."""
from __future__ import annotations

def rank_candidates(candidates, limit: int = 5):
    if limit < 0:
        raise ValueError("limit must be non-negative")
    return sorted(candidates, key=lambda item: (-item["score"], str(item["user_id"])))[:limit]
