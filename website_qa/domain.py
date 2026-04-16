"""Domain models for website question answering."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class WebDocument:
    url: str
    title: str
    text: str
    metadata: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class SourceAttribution:
    url: str
    title: str
    chunk_id: str
    score: float
    snippet: str


@dataclass(frozen=True)
class QAResult:
    answer: str
    confidence: float
    sources: list[SourceAttribution]
    safety_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "answer": self.answer,
            "confidence": round(self.confidence, 4),
            "sources": [asdict(source) for source in self.sources],
            "safety_flags": self.safety_flags,
        }

