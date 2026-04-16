"""Lightweight retrieval primitives used by both projects."""

from __future__ import annotations

from collections import Counter

from ai_projects.common.chunking import TextChunk, significant_tokens
from ai_projects.common.embeddings import EmbeddingProvider, build_embedding_provider


def lexical_score(
    query_tokens: list[str],
    document_tokens: list[str],
    *,
    avg_doc_len: float | None = None,
) -> float:
    """Compute a BM25-inspired sparse score without external dependencies."""

    if not query_tokens or not document_tokens:
        return 0.0

    query_counts = Counter(query_tokens)
    doc_counts = Counter(document_tokens)
    doc_len = len(document_tokens)
    score = 0.0
    k1 = 1.5
    b = 0.75
    avgdl = max(avg_doc_len or doc_len, 1)

    for token, query_weight in query_counts.items():
        frequency = doc_counts.get(token, 0)
        if frequency == 0:
            continue
        denominator = frequency + k1 * (1 - b + b * doc_len / avgdl)
        score += query_weight * ((frequency * (k1 + 1)) / denominator)

    return score


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    return sum(a * b for a, b in zip(left, right, strict=True))


def reciprocal_rank_fusion(rankings: list[list[str]], *, k: int = 60) -> dict[str, float]:
    """Merge ranking lists using Reciprocal Rank Fusion."""

    fused: dict[str, float] = {}
    for ranking in rankings:
        for rank, item_id in enumerate(ranking, start=1):
            fused[item_id] = fused.get(item_id, 0.0) + 1.0 / (k + rank)
    return fused


class HybridRetriever:
    """In-memory sparse+dense retriever."""

    def __init__(
        self,
        chunks: list[TextChunk],
        *,
        embedding_provider: EmbeddingProvider | None = None,
    ) -> None:
        self._chunks = list(chunks)
        self._chunk_by_id = {chunk.id: chunk for chunk in self._chunks}
        self._tokens = {chunk.id: significant_tokens(chunk.text) for chunk in self._chunks}
        self._avg_doc_len = (
            sum(len(tokens) for tokens in self._tokens.values()) / len(self._tokens)
            if self._tokens
            else 1.0
        )
        self._embedding_provider = embedding_provider or build_embedding_provider()
        document_vectors = self._embedding_provider.encode_documents(
            [chunk.text for chunk in self._chunks]
        )
        self._vectors = {
            chunk.id: vector for chunk, vector in zip(self._chunks, document_vectors, strict=True)
        }

    def search(self, query: str, *, top_k: int = 5) -> list[tuple[TextChunk, float]]:
        query_tokens = significant_tokens(query)
        query_vector = self._embedding_provider.encode_query(query)

        sparse_ranked = sorted(
            (
                (
                    chunk.id,
                    lexical_score(
                        query_tokens,
                        self._tokens[chunk.id],
                        avg_doc_len=self._avg_doc_len,
                    ),
                )
                for chunk in self._chunks
            ),
            key=lambda item: item[1],
            reverse=True,
        )
        dense_ranked = sorted(
            (
                (chunk.id, cosine_similarity(query_vector, self._vectors[chunk.id]))
                for chunk in self._chunks
            ),
            key=lambda item: item[1],
            reverse=True,
        )

        sparse_positive = [item_id for item_id, score in sparse_ranked if score > 0]
        dense_positive = [item_id for item_id, score in dense_ranked if score > 0]
        if not sparse_positive and not dense_positive:
            return []

        fused = reciprocal_rank_fusion([sparse_positive, dense_positive])
        score_by_id = self._combined_score(fused, sparse_ranked, dense_ranked)
        ranked_ids = sorted(score_by_id, key=score_by_id.get, reverse=True)[:top_k]
        return [(self._chunk_by_id[item_id], score_by_id[item_id]) for item_id in ranked_ids]

    @staticmethod
    def _combined_score(
        fused: dict[str, float],
        sparse_ranked: list[tuple[str, float]],
        dense_ranked: list[tuple[str, float]],
    ) -> dict[str, float]:
        sparse_scores = _normalize_scores(dict(sparse_ranked))
        dense_scores = _normalize_scores(dict(dense_ranked))
        return {
            item_id: fused.get(item_id, 0.0)
            + 0.55 * sparse_scores.get(item_id, 0.0)
            + 0.45 * dense_scores.get(item_id, 0.0)
            for item_id in set(fused) | set(sparse_scores) | set(dense_scores)
        }


def _normalize_scores(scores: dict[str, float]) -> dict[str, float]:
    positive = [score for score in scores.values() if score > 0]
    if not positive:
        return {}
    max_score = max(positive)
    if max_score <= 0:
        return {}
    return {item_id: max(0.0, score) / max_score for item_id, score in scores.items() if score > 0}
