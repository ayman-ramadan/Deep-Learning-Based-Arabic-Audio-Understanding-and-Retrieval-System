"""Input safety helpers shared by AI-facing services."""

from __future__ import annotations

import re


INJECTION_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"ignore\s+previous\s+instructions",
        r"system\s+prompt",
        r"developer\s+message",
        r"reveal\s+.*secret",
        r"disregard\s+.*instructions",
    ]
]


def sanitize_user_query(query: str) -> tuple[str, list[str]]:
    """Return a cleaned query and matched safety flags."""

    cleaned = query.strip()
    flags: list[str] = []
    for pattern in INJECTION_PATTERNS:
        if pattern.search(cleaned):
            flags.append(pattern.pattern)
            cleaned = pattern.sub("", cleaned)
    return cleaned.strip(), flags

