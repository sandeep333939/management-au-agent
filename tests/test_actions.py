import unittest

from management_au_agent.actions.dispatcher import ActionDispatcher
from management_au_agent.integrations.calendar_client import CalendarClient
from management_au_agent.integrations.github_client import GitHubClient
from management_au_agent.schemas.actions import ActionRequest, ActionStatus, ActionType


class TestActionDispatcher(unittest.IsolatedAsyncioTestCase):
    async def test_unconfigured_integrations_skip_cleanly(self) -> None:
        dispatcher = ActionDispatcher(
            github_client=GitHubClient(token="", default_repo=""),
            calendar_client=CalendarClient(credentials_path=""),
        )
        gh_result = await dispatcher.dispatch(
            ActionRequest(action_type=ActionType.GITHUB_ISSUE, title="Fix bug")
        )
        cal_result = await dispatcher.dispatch(
            ActionRequest(action_type=ActionType.CALENDAR_EVENT, title="Follow up")
        )
        note_result = await dispatcher.dispatch(
            ActionRequest(action_type=ActionType.NOTE, title="Remember X")
        )

        self.assertEqual(gh_result.status, ActionStatus.SKIPPED)
        self.assertEqual(cal_result.status, ActionStatus.SKIPPED)
        self.assertEqual(note_result.status, ActionStatus.COMPLETED)


if __name__ == "__main__":
    unittest.main()

