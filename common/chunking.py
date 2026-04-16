"""Text normalization and chunking utilities."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from ai_projects.common.arabic import (
    ARABIC_STOPWORDS,
    contains_arabic,
    normalize_arabic_stopword,
    normalize_arabic_token,
)

TOKEN_PATTERN = re.compile(r"[\w']+", re.UNICODE)
SENTENCE_PATTERN = re.compile(r"(?<=[.!?؟])\s+")
STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "how",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
    "with",
}
NORMALIZED_ARABIC_STOPWORDS = {normalize_arabic_stopword(word) for word in ARABIC_STOPWORDS}


@dataclass(frozen=True)
class TextChunk:
    """A text chunk with metadata used by retrieval and answer generation."""

    id: str
    text: str
    metadata: dict[str, object]


def normalize_text(text: str) -> str:
    """Normalize user-visible text while preserving case and language marks."""

    normalized = unicodedata.normalize("NFC", text)
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized.strip()


def tokenize(text: str) -> list[str]:
    """Tokenize text for lightweight lexical retrieval."""

    return [_canonical_token(match.group(0)) for match in TOKEN_PATTERN.finditer(text)]


def significant_tokens(text: str) -> list[str]:
    """Return query/document tokens after removing high-frequency stopwords."""

    return [
        token
        for token in tokenize(text)
        if token and token not in STOPWORDS and token not in NORMALIZED_ARABIC_STOPWORDS
    ]


def _canonical_token(token: str) -> str:
    token = token.casefold()
    if contains_arabic(token):
        return normalize_arabic_token(token)
    if token in {"used", "uses", "using"}:
        return "use"
    if token.endswith("ies") and len(token) > 4:
        return f"{token[:-3]}y"
    if token.endswith("s") and len(token) > 4:
        return token[:-1]
    return token


def split_sentences(text: str) -> list[str]:
    """Split text into sentence-like units for English and Arabic content."""

    clean_text = normalize_text(text)
    if not clean_text:
        return []
    return [sentence.strip() for sentence in SENTENCE_PATTERN.split(clean_text) if sentence.strip()]


def chunk_text(
    text: str,
    *,
    chunk_size: int = 180,
    overlap: int = 40,
    metadata: dict[str, object] | None = None,
    id_prefix: str = "chunk",
) -> list[TextChunk]:
    """Split text into overlapping token windows."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size")

    clean_text = normalize_text(text)
    words = clean_text.split()
    if not words:
        return []

    base_metadata = dict(metadata or {})
    chunks: list[TextChunk] = []
    start = 0
    chunk_index = 0
    step = chunk_size - overlap

    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk_metadata = {
            **base_metadata,
            "chunk_index": chunk_index,
            "token_start": start,
            "token_end": end,
        }
        chunks.append(
            TextChunk(
                id=f"{id_prefix}-{chunk_index}",
                text=" ".join(words[start:end]),
                metadata=chunk_metadata,
            )
        )
        if end == len(words):
            break
        start += step
        chunk_index += 1

    return chunks


def chunk_text_by_sentence(
    text: str,
    *,
    chunk_size: int = 140,
    overlap_sentences: int = 1,
    metadata: dict[str, object] | None = None,
    id_prefix: str = "chunk",
) -> list[TextChunk]:
    """Create chunks on sentence boundaries for better QA context."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap_sentences < 0:
        raise ValueError("overlap_sentences must be >= 0")

    sentences = split_sentences(text)
    if not sentences:
        return []

    chunks: list[TextChunk] = []
    current: list[str] = []
    current_tokens = 0
    sentence_start = 0
    base_metadata = dict(metadata or {})

    for sentence_index, sentence in enumerate(sentences):
        token_count = max(1, len(sentence.split()))
        if current and current_tokens + token_count > chunk_size:
            chunks.append(
                _build_sentence_chunk(
                    current,
                    base_metadata,
                    id_prefix,
                    len(chunks),
                    sentence_start,
                    sentence_index,
                )
            )
            overlap = current[-overlap_sentences:] if overlap_sentences else []
            sentence_start = max(sentence_start, sentence_index - len(overlap))
            current = list(overlap)
            current_tokens = sum(len(item.split()) for item in current)

        current.append(sentence)
        current_tokens += token_count

    if current:
        chunks.append(
            _build_sentence_chunk(
                current,
                base_metadata,
                id_prefix,
                len(chunks),
                sentence_start,
                len(sentences),
            )
        )

    return chunks


def _build_sentence_chunk(
    sentences: list[str],
    metadata: dict[str, object],
    id_prefix: str,
    chunk_index: int,
    sentence_start: int,
    sentence_end: int,
) -> TextChunk:
    chunk_metadata = {
        **metadata,
        "chunk_index": chunk_index,
        "sentence_start": sentence_start,
        "sentence_end": sentence_end,
        "language_hint": "ar" if contains_arabic(" ".join(sentences)) else "unknown",
    }
    return TextChunk(
        id=f"{id_prefix}-{chunk_index}",
        text=" ".join(sentences),
        metadata=chunk_metadata,
    )
