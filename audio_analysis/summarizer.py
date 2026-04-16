"""Transcript summarization."""

from __future__ import annotations

import re

from ai_projects.common.chunking import normalize_text, tokenize


def split_sentences(text: str) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", normalize_text(text))
    return [sentence.strip() for sentence in sentences if sentence.strip()]


class ExtractiveSummarizer:
    """Dependency-free summarizer suitable as an offline baseline."""

    def summarize(self, transcript: str, *, max_sentences: int = 4) -> str:
        sentences = split_sentences(transcript)
        if not sentences:
            return ""
        if len(tokenize(transcript)) < 100:
            return transcript

        frequencies: dict[str, int] = {}
        for token in tokenize(transcript):
            if len(token) <= 2:
                continue
            frequencies[token] = frequencies.get(token, 0) + 1

        scored: list[tuple[int, float, str]] = []
        for index, sentence in enumerate(sentences):
            tokens = tokenize(sentence)
            if not tokens:
                continue
            score = sum(frequencies.get(token, 0) for token in tokens) / len(tokens)
            scored.append((index, score, sentence))

        selected = sorted(
            sorted(scored, key=lambda item: item[1], reverse=True)[:max_sentences],
            key=lambda item: item[0],
        )
        return " ".join(sentence for _, _, sentence in selected)

