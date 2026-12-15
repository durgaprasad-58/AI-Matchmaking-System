"""Availability overlap scoring using shared days and time-slot labels."""
from __future__ import annotations

from .preprocessing import tokens, value

def _availability_parts(profile):
    raw = value(profile, "availability")
    days = value(profile, "available_days")
    slots = value(profile, "time_slots")
    if isinstance(raw, dict):
        days = days if days is not None else raw.get("days")
        slots = slots if slots is not None else raw.get("time_slots", raw.get("slots"))
    return tokens(days), tokens(slots)

def availability_compatibility(first, second) -> float | None:
    days_a, slots_a = _availability_parts(first)
    days_b, slots_b = _availability_parts(second)
    comparisons = []
    if days_a or days_b:
        union = days_a | days_b
        comparisons.append(100.0 * len(days_a & days_b) / len(union) if union else 0.0)
    if slots_a or slots_b:
        union = slots_a | slots_b
        comparisons.append(100.0 * len(slots_a & slots_b) / len(union) if union else 0.0)
    return sum(comparisons) / len(comparisons) if comparisons else None
