"""Schemas for meetings, summaries, decisions, and action items."""

from datetime import datetime, timezone
from uuid import uuid4

from pydantic import BaseModel, Field

from management_au_agent.schemas.audio import TranscriptSegment


class ActionItemSchema(BaseModel):
    """Extracted action item from a meeting."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    description: str = ""
    assignee: str | None = None
    due_date: str | None = None
    priority: str = "medium"
    status: str = "pending"


class DecisionSchema(BaseModel):
    """Key decision captured during a meeting."""

    summary: str
    owner: str | None = None


class MeetingSummary(BaseModel):
    """Structured summary produced by the intelligence layer."""

    overview: str = ""
    key_points: list[str] = Field(default_factory=list)
    decisions: list[DecisionSchema] = Field(default_factory=list)
    action_items: list[ActionItemSchema] = Field(default_factory=list)


class MeetingCreate(BaseModel):
    """Payload to create or register a new meeting."""

    title: str
    participants: list[str] = Field(default_factory=list)


class MeetingRecord(BaseModel):
    """Persisted meeting record."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    participants: list[str] = Field(default_factory=list)
    transcript: list[TranscriptSegment] = Field(default_factory=list)
    summary: MeetingSummary = Field(default_factory=MeetingSummary)

