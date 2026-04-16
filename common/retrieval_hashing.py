"""Deterministic hashing vectors used by the offline retrieval fallback."""

from __future__ import annotations

import hashlib
import math

from ai_projects.common.chunking import significant_tokens


def hashed_embedding(text: str, *, dimensions: int = 256) -> list[float]:
    """Create a deterministic signed hashing vector."""

    vector = [0.0] * dimensions
    for token in significant_tokens(text):
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        bucket = int.from_bytes(digest[:4], "big") % dimensions
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[bucket] += sign

    norm = math.sqrt(sum(value * value for value in vector))
    if norm == 0:
        return vector
    return [value / norm for value in vector]

