"""GitHub REST API client for creating issues from meeting action items."""

from typing import Any

import httpx

from management_au_agent.core.config import get_settings


class GitHubClient:
    """Async GitHub client using httpx."""

    def __init__(self, token: str | None = None, default_repo: str | None = None) -> None:
        settings = get_settings()
        self.token = token if token is not None else settings.github_token
        self.default_repo = default_repo if default_repo is not None else settings.github_default_repo
        self.api_base = "https://api.github.com"

    @property
    def is_configured(self) -> bool:
        """Return True if both token and default repository are configured."""
        return bool(self.token and self.default_repo)

    async def create_issue(
        self,
        title: str,
        body: str = "",
        repo: str | None = None,
        labels: list[str] | None = None,
    ) -> dict[str, Any]:
        """Create a GitHub issue in the target repository."""
        target_repo = repo or self.default_repo
        if not self.token or not target_repo:
            raise ValueError("GitHub token and repository must be configured")

        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        payload: dict[str, Any] = {"title": title, "body": body}
        if labels:
            payload["labels"] = labels

        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                f"{self.api_base}/repos/{target_repo}/issues",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            return dict(response.json())

