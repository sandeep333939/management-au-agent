"""SQLAlchemy async repository for meetings, transcript segments, and action items."""

import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from management_au_agent.database.models import ActionItemModel, MeetingModel, TranscriptSegmentModel
from management_au_agent.schemas.audio import TranscriptSegment
from management_au_agent.schemas.meeting import MeetingCreate, MeetingRecord, MeetingSummary


class MeetingRepository:
    """Data-access layer for persisted meetings."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_meeting(self, payload: MeetingCreate) -> MeetingRecord:
        """Create and persist a new meeting record."""
        model = MeetingModel(
            title=payload.title,
            participants_json=json.dumps(payload.participants),
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_record(model)

    async def add_segments(self, meeting_id: str, segments: list[TranscriptSegment]) -> None:
        """Persist transcript segments for an existing meeting."""
        for seg in segments:
            self.session.add(
                TranscriptSegmentModel(
                    meeting_id=meeting_id,
                    speaker=seg.speaker,
                    start_time=seg.start,
                    end_time=seg.end,
                    text=seg.text,
                    confidence=seg.confidence,
                )
            )
        await self.session.commit()

    async def save_summary(self, meeting_id: str, summary: MeetingSummary) -> None:
        """Persist a meeting summary and its extracted action items."""
        stmt = select(MeetingModel).where(MeetingModel.id == meeting_id)
        result = await self.session.execute(stmt)
        meeting = result.scalar_one_or_none()
        if meeting is None:
            return

        meeting.overview = summary.overview
        meeting.summary_json = summary.model_dump_json()
        for item in summary.action_items:
            self.session.add(
                ActionItemModel(
                    id=item.id,
                    meeting_id=meeting_id,
                    title=item.title,
                    description=item.description,
                    assignee=item.assignee,
                    due_date=item.due_date,
                    priority=item.priority,
                    status=item.status,
                )
            )
        await self.session.commit()

    async def get_meeting(self, meeting_id: str) -> MeetingRecord | None:
        """Fetch a meeting with its transcript segments."""
        stmt = (
            select(MeetingModel)
            .where(MeetingModel.id == meeting_id)
            .options(selectinload(MeetingModel.segments))
        )
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_record(model) if model is not None else None

    async def list_meetings(self, limit: int = 50) -> list[MeetingRecord]:
        """List recent meetings ordered by creation timestamp descending."""
        stmt = (
            select(MeetingModel)
            .order_by(MeetingModel.created_at.desc())
            .limit(limit)
            .options(selectinload(MeetingModel.segments))
        )
        result = await self.session.execute(stmt)
        return [self._to_record(m) for m in result.scalars().all()]

    @staticmethod
    def _to_record(model: MeetingModel) -> MeetingRecord:
        participants = json.loads(model.participants_json or "[]")
        summary_raw = json.loads(model.summary_json or "{}")
        summary = MeetingSummary(**summary_raw) if summary_raw else MeetingSummary(overview=model.overview)
        segments = [
            TranscriptSegment(
                start=s.start_time,
                end=s.end_time,
                text=s.text,
                speaker=s.speaker,
                confidence=s.confidence,
            )
            for s in getattr(model, "segments", [])
        ]
        return MeetingRecord(
            id=model.id,
            title=model.title,
            created_at=model.created_at,
            participants=participants,
            transcript=segments,
            summary=summary,
        )

