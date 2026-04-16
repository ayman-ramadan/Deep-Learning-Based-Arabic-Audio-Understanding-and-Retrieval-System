"""Semantic search over transcript segments."""

from __future__ import annotations

from ai_projects.audio_analysis.domain import SearchHit, TranscriptSegment
from ai_projects.common.chunking import TextChunk, chunk_text
from ai_projects.common.retrieval import HybridRetriever


class TranscriptSearchIndex:
    """Build and query an in-memory transcript index."""

    def __init__(self, segments: list[TranscriptSegment]) -> None:
        self._chunks = self._build_chunks(segments)
        self._retriever = HybridRetriever(self._chunks)

    def search(self, query: str, *, top_k: int = 5) -> list[SearchHit]:
        if not query.strip():
            return []

        hits: list[SearchHit] = []
        for chunk, score in self._retriever.search(query, top_k=top_k):
            hits.append(
                SearchHit(
                    text=chunk.text,
                    score=round(score, 4),
                    start_seconds=float(chunk.metadata.get("start_seconds", 0.0)),
                    end_seconds=float(chunk.metadata.get("end_seconds", 0.0)),
                    speaker=str(chunk.metadata.get("speaker", "SPEAKER_00")),
                )
            )
        return hits

    @staticmethod
    def _build_chunks(segments: list[TranscriptSegment]) -> list[TextChunk]:
        chunks: list[TextChunk] = []
        for segment_index, segment in enumerate(segments):
            segment_chunks = chunk_text(
                segment.text,
                chunk_size=90,
                overlap=20,
                metadata={
                    "start_seconds": segment.start_seconds,
                    "end_seconds": segment.end_seconds,
                    "speaker": segment.speaker,
                    "segment_index": segment_index,
                },
                id_prefix=f"audio-{segment_index}",
            )
            chunks.extend(segment_chunks)
        return chunks

