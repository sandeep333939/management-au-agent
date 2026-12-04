"""Schemas for audio ingestion, VAD, transcription, and diarization."""

from datetime import datetime, timezone
from pydantic import BaseModel, Field


class AudioChunk(BaseModel):
    """Raw or normalized PCM audio chunk."""

    meeting_id: str
    sequence_id: int = 0
    sample_rate: int = 16000
    channels: int = 1
    data: bytes
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class VADResult(BaseModel):
    """Voice Activity Detection result for an audio chunk."""

    is_speech: bool
    energy: float = 0.0
    confidence: float = 0.0


class SpeakerSegment(BaseModel):
    """Diarized speaker turn interval."""

    speaker: str = "SPEAKER_00"
    start: float
    end: float


class TranscriptSegment(BaseModel):
    """Transcribed text segment with optional speaker attribution."""

    start: float
    end: float
    text: str
    speaker: str = "SPEAKER_00"
    confidence: float = 1.0

