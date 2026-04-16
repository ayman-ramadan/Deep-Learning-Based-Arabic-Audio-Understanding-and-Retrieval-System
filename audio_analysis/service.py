"""Application service for intelligent audio analysis."""

from __future__ import annotations

from pathlib import Path

from ai_projects.audio_analysis.asr import ASRProvider, TranscriptSidecarASRProvider
from ai_projects.audio_analysis.domain import AudioAnalysisResult, TranscriptSegment
from ai_projects.audio_analysis.preprocessing import clean_transcript, validate_audio_path
from ai_projects.audio_analysis.search import TranscriptSearchIndex
from ai_projects.audio_analysis.summarizer import ExtractiveSummarizer


class AudioAnalysisService:
    """Coordinates ASR, summarization, and transcript semantic search."""

    def __init__(
        self,
        *,
        asr_provider: ASRProvider | None = None,
        summarizer: ExtractiveSummarizer | None = None,
    ) -> None:
        self.asr_provider = asr_provider or TranscriptSidecarASRProvider()
        self.summarizer = summarizer or ExtractiveSummarizer()

    def process_audio(self, audio_path: Path, *, query: str = "", top_k: int = 5) -> AudioAnalysisResult:
        warnings = validate_audio_path(audio_path)
        segments = self.asr_provider.transcribe(audio_path)
        return self._analyze_segments(segments, query=query, top_k=top_k, warnings=warnings)

    def process_transcript(
        self,
        transcript: str,
        *,
        query: str = "",
        top_k: int = 5,
    ) -> AudioAnalysisResult:
        segment = TranscriptSegment(text=clean_transcript(transcript))
        return self._analyze_segments([segment], query=query, top_k=top_k, warnings=[])

    def _analyze_segments(
        self,
        segments: list[TranscriptSegment],
        *,
        query: str,
        top_k: int,
        warnings: list[str],
    ) -> AudioAnalysisResult:
        cleaned_segments = [
            TranscriptSegment(
                text=clean_transcript(segment.text),
                start_seconds=segment.start_seconds,
                end_seconds=segment.end_seconds,
                speaker=segment.speaker,
                confidence=segment.confidence,
            )
            for segment in segments
            if clean_transcript(segment.text)
        ]
        if not cleaned_segments:
            raise ValueError("No speech transcript available for analysis.")

        transcript = " ".join(segment.text for segment in cleaned_segments)
        summary = self.summarizer.summarize(transcript)
        index = TranscriptSearchIndex(cleaned_segments)
        search_results = index.search(query, top_k=top_k)
        return AudioAnalysisResult(
            transcript=transcript,
            summary=summary,
            search_results=search_results,
            warnings=warnings,
        )

