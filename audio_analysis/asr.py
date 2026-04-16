"""ASR provider abstractions."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from ai_projects.audio_analysis.domain import TranscriptSegment
from ai_projects.common.chunking import normalize_text


class ASRProvider(Protocol):
    """Protocol implemented by speech-to-text backends."""

    def transcribe(self, audio_path: Path) -> list[TranscriptSegment]:
        """Transcribe an audio file into timestamped text segments."""


class TranscriptSidecarASRProvider:
    """Development ASR adapter that reads a transcript sidecar.

    For `meeting.wav`, this provider looks for `meeting.txt`. This makes the
    pipeline executable in offline classrooms while preserving the same service
    interface used by Whisper or Wav2Vec adapters.
    """

    def transcribe(self, audio_path: Path) -> list[TranscriptSegment]:
        sidecar = audio_path.with_suffix(".txt")
        if not sidecar.exists():
            raise FileNotFoundError(
                f"No transcript sidecar found for {audio_path}. Expected {sidecar}."
            )
        transcript = normalize_text(sidecar.read_text(encoding="utf-8"))
        if not transcript:
            raise ValueError(f"Transcript sidecar is empty: {sidecar}")
        return [TranscriptSegment(text=transcript)]

