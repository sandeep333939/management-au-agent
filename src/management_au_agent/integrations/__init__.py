"""External service integrations (GitHub, Calendar)."""

from management_au_agent.integrations.calendar_client import CalendarClient
from management_au_agent.integrations.github_client import GitHubClient

__all__ = ["CalendarClient", "GitHubClient"]

