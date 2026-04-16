"""Audio and transcript preprocessing helpers."""

from __future__ import annotations

from pathlib import Path

from ai_projects.common.chunking import normalize_text


SUPPORTED_AUDIO_SUFFIXES = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}


def validate_audio_path(audio_path: Path) -> list[str]:
    """Validate basic file shape and return non-fatal warnings."""

    warnings: list[str] = []
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file does not exist: {audio_path}")
    if audio_path.suffix.casefold() not in SUPPORTED_AUDIO_SUFFIXES:
        raise ValueError(f"Unsupported audio format: {audio_path.suffix}")
    if audio_path.stat().st_size == 0:
        raise ValueError(f"Audio file is empty: {audio_path}")
    if audio_path.suffix.casefold() != ".wav":
        warnings.append("Audio should be normalized to 16 kHz mono WAV before production ASR.")
    return warnings


def clean_transcript(text: str) -> str:
    """Normalize transcript text and remove common filler repetitions lightly."""

    cleaned = normalize_text(text)
    fillers = ["umm", "uh", "erm"]
    for filler in fillers:
        cleaned = cleaned.replace(f" {filler} ", " ")
    return normalize_text(cleaned)

