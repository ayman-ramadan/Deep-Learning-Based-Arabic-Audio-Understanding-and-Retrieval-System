"""Embedding providers for retrieval.

The project defaults to a deterministic local hashing provider so tests and
classroom demos work offline. Set `AI_PROJECTS_EMBEDDING_BACKEND` to
`sentence-transformers` to use a real multilingual/Arabic embedding model.
"""

from __future__ import annotations

import os
from typing import Protocol

from ai_projects.common.retrieval_hashing import hashed_embedding


DEFAULT_SENTENCE_TRANSFORMER_MODEL = "intfloat/multilingual-e5-base"


class EmbeddingProvider(Protocol):
    """Encodes documents and queries into comparable dense vectors."""

    name: str

    def encode_documents(self, texts: list[str]) -> list[list[float]]:
        """Encode corpus chunks."""

    def encode_query(self, query: str) -> list[float]:
        """Encode one user query."""


class HashingEmbeddingProvider:
    """Dependency-free embedding provider used as a reliable fallback."""

    name = "hashing"

    def __init__(self, *, dimensions: int = 256) -> None:
        self.dimensions = dimensions

    def encode_documents(self, texts: list[str]) -> list[list[float]]:
        return [hashed_embedding(text, dimensions=self.dimensions) for text in texts]

    def encode_query(self, query: str) -> list[float]:
        return hashed_embedding(query, dimensions=self.dimensions)


class SentenceTransformerEmbeddingProvider:
    """SentenceTransformers adapter for Arabic and multilingual semantic search."""

    def __init__(self, model_name: str = DEFAULT_SENTENCE_TRANSFORMER_MODEL) -> None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise RuntimeError(
                "Install ML extras first: pip install -e \".[ml]\""
            ) from exc

        self.name = model_name
        self.model_name = model_name
        self._model = SentenceTransformer(model_name)
        self._uses_e5_prefix = "e5" in model_name.casefold()

    def encode_documents(self, texts: list[str]) -> list[list[float]]:
        prepared = [self._prepare_document(text) for text in texts]
        return self._encode(prepared)

    def encode_query(self, query: str) -> list[float]:
        return self._encode([self._prepare_query(query)])[0]

    def _prepare_document(self, text: str) -> str:
        return f"passage: {text}" if self._uses_e5_prefix else text

    def _prepare_query(self, query: str) -> str:
        return f"query: {query}" if self._uses_e5_prefix else query

    def _encode(self, texts: list[str]) -> list[list[float]]:
        vectors = self._model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return [vector.astype(float).tolist() for vector in vectors]


def build_embedding_provider() -> EmbeddingProvider:
    """Build the configured embedding backend."""

    backend = os.getenv("AI_PROJECTS_EMBEDDING_BACKEND", "hashing").casefold()
    if backend in {"hashing", "local", "fallback"}:
        return HashingEmbeddingProvider()
    if backend in {"sentence-transformers", "sentence_transformers", "st"}:
        model_name = os.getenv("AI_PROJECTS_EMBEDDING_MODEL", DEFAULT_SENTENCE_TRANSFORMER_MODEL)
        return SentenceTransformerEmbeddingProvider(model_name)
    raise ValueError(f"Unsupported embedding backend: {backend}")

