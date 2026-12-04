"""High-level meeting memory manager coordinating DB and transcript files."""

from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from management_au_agent.core.config import get_settings
from management_au_agent.memory.repository import MeetingRepository
from management_au_agent.schemas.audio import TranscriptSegment
from management_au_agent.schemas.meeting import MeetingCreate, MeetingRecord, MeetingSummary


class MemoryManager:
    """Coordinates persistent meeting storage and local transcript exports."""

    def __init__(self, session: AsyncSession, transcripts_dir: Path | None = None) -> None:
        self.repo = MeetingRepository(session)
        self.transcripts_dir = transcripts_dir or get_settings().transcripts_dir

    async def start_meeting(self, title: str, participants: list[str] | None = None) -> MeetingRecord:
        """Create a new meeting record."""
        return await self.repo.create_meeting(
            MeetingCreate(title=title, participants=participants or [])
        )

    async def record_segments(self, meeting_id: str, segments: list[TranscriptSegment]) -> None:
        """Store transcript segments in the database and append to transcript file."""
        if not segments:
            return
        await self.repo.add_segments(meeting_id, segments)
        self.transcripts_dir.mkdir(parents=True, exist_ok=True)
        transcript_file = self.transcripts_dir / f"{meeting_id}.txt"
        lines = [f"[{s.start:.2f}-{s.end:.2f}] {s.speaker}: {s.text}" for s in segments]
        with transcript_file.open("a", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")

    async def finalize_summary(self, meeting_id: str, summary: MeetingSummary) -> None:
        """Save the final meeting summary."""
        await self.repo.save_summary(meeting_id, summary)

    async def get_meeting(self, meeting_id: str) -> MeetingRecord | None:
        """Retrieve a meeting by ID."""
        return await self.repo.get_meeting(meeting_id)

    async def list_meetings(self, limit: int = 50) -> list[MeetingRecord]:
        """List recent meetings."""
        return await self.repo.list_meetings(limit=limit)

