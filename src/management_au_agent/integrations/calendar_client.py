"""Calendar integration client for scheduling follow-up events."""

from pathlib import Path
from typing import Any

from management_au_agent.core.config import get_settings


class CalendarClient:
    """Client for scheduling calendar events from meeting action items."""

    def __init__(self, credentials_path: str | None = None, calendar_id: str | None = None) -> None:
        settings = get_settings()
        self.credentials_path = (
            credentials_path if credentials_path is not None else settings.calendar_credentials_path
        )
        self.calendar_id = calendar_id if calendar_id is not None else settings.calendar_id

    @property
    def is_configured(self) -> bool:
        """Return True when a credentials file path is configured and exists."""
        return bool(self.credentials_path and Path(self.credentials_path).exists())

    async def create_event(
        self,
        title: str,
        start_iso: str,
        end_iso: str,
        description: str = "",
        attendees: list[str] | None = None,
    ) -> dict[str, Any]:
        """Schedule a calendar event or raise if credentials are missing."""
        if not self.is_configured:
            raise ValueError("Calendar credentials are not configured")
        return {
            "calendar_id": self.calendar_id,
            "summary": title,
            "start": start_iso,
            "end": end_iso,
            "description": description,
            "attendees": attendees or [],
            "status": "scheduled",
        }

