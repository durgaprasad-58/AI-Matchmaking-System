"""Stable ranking helpers."""
from __future__ import annotations

def rank_candidates(candidates, limit: int = 5):
    if limit < 0:
        raise ValueError("limit must be non-negative")
    # Python's stable sort retains dataset order for equal scores, matching the
    # original top_matches implementation.
    return sorted(candidates, key=lambda item: item["score"], reverse=True)[:limit]
