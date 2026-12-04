"""Audio ingestion for streaming chunks and saved meeting recordings."""

from collections.abc import AsyncIterator
from pathlib import Path

from management_au_agent.core.config import get_settings
from management_au_agent.schemas.audio import AudioChunk


class AudioIngestor:
    """Buffers incoming audio chunks and persists meeting audio files."""

    def __init__(self, sample_rate: int | None = None, channels: int | None = None) -> None:
        settings = get_settings()
        self.sample_rate = sample_rate or settings.audio_sample_rate
        self.channels = channels or settings.audio_channels
        self._buffers: dict[str, bytearray] = {}

    def push_chunk(self, chunk: AudioChunk) -> int:
        """Append an audio chunk to the meeting buffer and return total buffered bytes."""
        buf = self._buffers.setdefault(chunk.meeting_id, bytearray())
        buf.extend(chunk.data)
        return len(buf)

    def get_buffer(self, meeting_id: str) -> bytes:
        """Return buffered PCM bytes for a meeting."""
        return bytes(self._buffers.get(meeting_id, b""))

    def clear_buffer(self, meeting_id: str) -> None:
        """Discard buffered audio for a meeting."""
        self._buffers.pop(meeting_id, None)

    def save_raw(self, meeting_id: str, output_dir: Path | None = None) -> Path:
        """Persist buffered raw PCM bytes to disk."""
        target_dir = output_dir or get_settings().meetings_dir
        target_dir.mkdir(parents=True, exist_ok=True)
        path = target_dir / f"{meeting_id}.pcm"
        path.write_bytes(self.get_buffer(meeting_id))
        return path

    async def stream_file(self, file_path: Path, meeting_id: str, chunk_bytes: int = 32000) -> AsyncIterator[AudioChunk]:
        """Yield AudioChunk objects from a local audio file."""
        data = file_path.read_bytes()
        for idx, offset in enumerate(range(0, len(data), chunk_bytes)):
            yield AudioChunk(
                meeting_id=meeting_id,
                sequence_id=idx,
                sample_rate=self.sample_rate,
                channels=self.channels,
                data=data[offset : offset + chunk_bytes],
            )

