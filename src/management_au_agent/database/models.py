"""SQLAlchemy ORM models for meetings, transcripts, and action items."""

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base declarative class for ORM models."""


class MeetingModel(Base):
    """Persisted meeting metadata and summary."""

    __tablename__ = "meetings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
    participants_json: Mapped[str] = mapped_column(Text, default="[]")
    overview: Mapped[str] = mapped_column(Text, default="")
    summary_json: Mapped[str] = mapped_column(Text, default="{}")

    segments: Mapped[list["TranscriptSegmentModel"]] = relationship(
        back_populates="meeting",
        cascade="all, delete-orphan",
    )
    action_items: Mapped[list["ActionItemModel"]] = relationship(
        back_populates="meeting",
        cascade="all, delete-orphan",
    )


class TranscriptSegmentModel(Base):
    """Persisted transcript segment for a meeting."""

    __tablename__ = "transcript_segments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    meeting_id: Mapped[str] = mapped_column(ForeignKey("meetings.id", ondelete="CASCADE"))
    speaker: Mapped[str] = mapped_column(String(64), default="SPEAKER_00")
    start_time: Mapped[float] = mapped_column(Float, default=0.0)
    end_time: Mapped[float] = mapped_column(Float, default=0.0)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=1.0)

    meeting: Mapped[MeetingModel] = relationship(back_populates="segments")


class ActionItemModel(Base):
    """Persisted action item extracted from a meeting."""

    __tablename__ = "action_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    meeting_id: Mapped[str] = mapped_column(ForeignKey("meetings.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    assignee: Mapped[str | None] = mapped_column(String(128), nullable=True)
    due_date: Mapped[str | None] = mapped_column(String(64), nullable=True)
    priority: Mapped[str] = mapped_column(String(32), default="medium")
    status: Mapped[str] = mapped_column(String(32), default="pending")

    meeting: Mapped[MeetingModel] = relationship(back_populates="action_items")

