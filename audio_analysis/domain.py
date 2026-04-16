"""Domain models for audio analysis."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class TranscriptSegment:
    text: str
    start_seconds: float = 0.0
    end_seconds: float = 0.0
    speaker: str = "SPEAKER_00"
    confidence: float = 1.0


@dataclass(frozen=True)
class SearchHit:
    text: str
    score: float
    start_seconds: float
    end_seconds: float
    speaker: str


@dataclass(frozen=True)
class AudioAnalysisResult:
    transcript: str
    summary: str
    search_results: list[SearchHit] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "transcript": self.transcript,
            "summary": self.summary,
            "search_results": [asdict(result) for result in self.search_results],
            "warnings": self.warnings,
        }

