"""Profile field normalization and text preprocessing."""
from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from typing import Any

FIELD_ALIASES = {
    "user_id": ("user_id", "id"),
    "professional_summary": ("professional_summary",),
    "about_me": ("about_me",),
    "mbti": ("MBTI", "mbti"),
    "location": ("location", "city"),
    "interests": ("interests", "intrests"),
    "skills": ("skills", "skill_set"),
    "skills_to_teach": ("skills_to_teach", "teach_skills"),
    "skills_to_learn": ("skills_to_learn", "learn_skills"),
    "goals": ("goals", "goal"),
    "purposes": ("purposes", "matching_purposes", "preferred_matching_purposes"),
    "availability": ("availability",),
    "available_days": ("available_days", "days_available"),
    "time_slots": ("time_slots", "available_time_slots"),
}

def value(profile: Any, key: str, default: Any = None) -> Any:
    """Read a canonical field from a dict, pandas Series, or profile-like object."""
    aliases = FIELD_ALIASES.get(key, (key,))
    for name in aliases:
        try:
            item = profile.get(name, default) if isinstance(profile, Mapping) else profile[name]
        except (KeyError, TypeError, IndexError, AttributeError):
            item = getattr(profile, name, default)
        if item is not None:
            return item
    return default

def tokens(value_: Any) -> set[str]:
    """Normalize comma-separated strings or iterables into lowercase tokens."""
    if value_ is None:
        return set()
    if isinstance(value_, str):
        raw = re.split(r"[,;|\n]", value_)
    elif isinstance(value_, Mapping):
        raw = list(value_.keys())
    elif isinstance(value_, Iterable):
        raw = list(value_)
    else:
        raw = [value_]
    return {str(item).strip().casefold() for item in raw if str(item).strip()}

def profile_text(profile: Any) -> str:
    """Keep the legacy text input exactly summary + about-me."""
    parts = (value(profile, "professional_summary", ""), value(profile, "about_me", ""))
    return " ".join(str(part) for part in parts if part is not None).strip()
