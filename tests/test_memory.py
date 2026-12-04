from pathlib import Path
import tempfile
import unittest

from management_au_agent.database.connection import close_db, get_session_factory, init_db
from management_au_agent.memory.manager import MemoryManager
from management_au_agent.schemas.audio import TranscriptSegment
from management_au_agent.schemas.meeting import ActionItemSchema, MeetingSummary


class TestMemoryManager(unittest.IsolatedAsyncioTestCase):
    async def test_meeting_lifecycle_persistence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            db_url = f"sqlite+aiosqlite:///{(tmp_path / 'test.db').as_posix()}"
            await init_db(db_url)
            try:
                factory = get_session_factory()
                async with factory() as session:
                    manager = MemoryManager(session, transcripts_dir=tmp_path / "transcripts")
                    meeting = await manager.start_meeting("Architecture Sync", ["Alice", "Bob"])
                    await manager.record_segments(
                        meeting.id,
                        [TranscriptSegment(start=0.0, end=1.5, text="Kickoff", speaker="Alice")],
                    )
                    await manager.finalize_summary(
                        meeting.id,
                        MeetingSummary(
                            overview="Aligned on architecture.",
                            action_items=[ActionItemSchema(title="Draft RFC", assignee="Bob")],
                        ),
                    )
                    loaded = await manager.get_meeting(meeting.id)
                    self.assertIsNotNone(loaded)
                    assert loaded is not None
                    self.assertEqual(loaded.title, "Architecture Sync")
                    self.assertEqual(len(loaded.transcript), 1)
                    self.assertEqual(loaded.summary.overview, "Aligned on architecture.")
            finally:
                await close_db()


if __name__ == "__main__":
    unittest.main()

