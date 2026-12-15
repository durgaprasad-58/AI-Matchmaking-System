"""Legacy city matching, with unknown locations omitted from hybrid scores."""
from __future__ import annotations

from .preprocessing import value

def location_score(first, second) -> float:
    return 100.0 if first == second else 50.0

def location_compatibility(first, second) -> float | None:
    a, b = value(first, "location"), value(second, "location")
    if a is None or b is None or not str(a).strip() or not str(b).strip():
        return None
    return location_score(str(a).strip().casefold(), str(b).strip().casefold())
