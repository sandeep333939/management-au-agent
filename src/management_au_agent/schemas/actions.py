"""Schemas for autonomous action dispatching."""

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class ActionType(StrEnum):
    """Supported external action types."""

    GITHUB_ISSUE = "github_issue"
    CALENDAR_EVENT = "calendar_event"
    NOTE = "note"


class ActionStatus(StrEnum):
    """Execution status for dispatched actions."""

    PENDING = "pending"
    COMPLETED = "completed"
    SKIPPED = "skipped"
    FAILED = "failed"


class ActionRequest(BaseModel):
    """Request to execute an action derived from a meeting."""

    action_type: ActionType
    title: str
    payload: dict[str, Any] = Field(default_factory=dict)
    meeting_id: str | None = None


class ActionResult(BaseModel):
    """Outcome of dispatching an action."""

    action_type: ActionType
    status: ActionStatus
    detail: str = ""
    external_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

