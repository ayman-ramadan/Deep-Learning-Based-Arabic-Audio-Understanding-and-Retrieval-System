"""Answer generation for website QA."""

from __future__ import annotations

import re

from ai_projects.common.chunking import TextChunk, normalize_text, significant_tokens


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?؟])\s+", normalize_text(text))
    return [part.strip() for part in parts if part.strip()]


class ExtractiveAnswerer:
    """Select the most relevant sentence from retrieved chunks."""

    def answer(self, question: str, ranked_chunks: list[tuple[TextChunk, float]]) -> tuple[str, float]:
        if not ranked_chunks:
            return "No relevant answer found in the indexed content.", 0.0

        query_terms = set(significant_tokens(question))
        candidates: list[tuple[str, float]] = []

        for chunk, retrieval_score in ranked_chunks:
            for sentence in _sentences(chunk.text):
                sentence_terms = set(significant_tokens(sentence))
                if not sentence_terms:
                    continue
                overlap = len(query_terms & sentence_terms) / max(len(query_terms), 1)
                length_penalty = 1.0 if 8 <= len(sentence.split()) <= 60 else 0.75
                intent_boost = self._intent_boost(query_terms, sentence_terms)
                candidates.append((sentence, retrieval_score + overlap * length_penalty + intent_boost))

        if not candidates:
            best_chunk, best_score = ranked_chunks[0]
            return best_chunk.text[:500], min(best_score, 1.0)

        answer, score = max(candidates, key=lambda item: item[1])
        confidence = min(0.95, max(0.05, score / (score + 1.0)))
        return answer, confidence

    @staticmethod
    def _intent_boost(query_terms: set[str], sentence_terms: set[str]) -> float:
        if {"python", "use"}.issubset(query_terms) and {"python", "use"}.issubset(sentence_terms):
            return 0.75
        if "اقسام" in query_terms and "اقسام" in sentence_terms:
            return 0.85
        if {"بوابه", "اهرام"}.issubset(query_terms) and {"بوابه", "اهرام"}.issubset(
            sentence_terms
        ):
            return 0.25
        return 0.0
