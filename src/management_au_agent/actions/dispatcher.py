"""Dispatches extracted meeting actions to external integrations."""

from management_au_agent.core.logging import get_logger
from management_au_agent.integrations.calendar_client import CalendarClient
from management_au_agent.integrations.github_client import GitHubClient
from management_au_agent.schemas.actions import ActionRequest, ActionResult, ActionStatus, ActionType

logger = get_logger(__name__)


class ActionDispatcher:
    """Routes ActionRequest objects to GitHub, Calendar, or local notes."""

    def __init__(
        self,
        github_client: GitHubClient | None = None,
        calendar_client: CalendarClient | None = None,
    ) -> None:
        self.github = github_client or GitHubClient()
        self.calendar = calendar_client or CalendarClient()

    async def dispatch(self, request: ActionRequest) -> ActionResult:
        """Execute a single ActionRequest and return an ActionResult."""
        if request.action_type == ActionType.GITHUB_ISSUE:
            if not self.github.is_configured:
                return ActionResult(
                    action_type=request.action_type,
                    status=ActionStatus.SKIPPED,
                    detail="GitHub integration is not configured",
                )
            try:
                issue = await self.github.create_issue(
                    title=request.title,
                    body=str(request.payload.get("description", "")),
                    repo=request.payload.get("repo"),
                    labels=request.payload.get("labels"),
                )
                return ActionResult(
                    action_type=request.action_type,
                    status=ActionStatus.COMPLETED,
                    detail="Created GitHub issue",
                    external_id=str(issue.get("number", "")),
                    metadata={"url": issue.get("html_url", "")},
                )
            except Exception as exc:
                logger.warning("GitHub dispatch failed: %s", exc)
                return ActionResult(
                    action_type=request.action_type,
                    status=ActionStatus.FAILED,
                    detail=str(exc),
                )

        if request.action_type == ActionType.CALENDAR_EVENT:
            if not self.calendar.is_configured:
                return ActionResult(
                    action_type=request.action_type,
                    status=ActionStatus.SKIPPED,
                    detail="Calendar integration is not configured",
                )
            try:
                event = await self.calendar.create_event(
                    title=request.title,
                    start_iso=str(request.payload.get("start_iso", "")),
                    end_iso=str(request.payload.get("end_iso", "")),
                    description=str(request.payload.get("description", "")),
                    attendees=request.payload.get("attendees"),
                )
                return ActionResult(
                    action_type=request.action_type,
                    status=ActionStatus.COMPLETED,
                    detail="Scheduled calendar event",
                    metadata=event,
                )
            except Exception as exc:
                logger.warning("Calendar dispatch failed: %s", exc)
                return ActionResult(
                    action_type=request.action_type,
                    status=ActionStatus.FAILED,
                    detail=str(exc),
                )

        return ActionResult(
            action_type=request.action_type,
            status=ActionStatus.COMPLETED,
            detail="Recorded local note action",
            metadata=request.payload,
        )

