import json
import unittest

from management_au_agent.intelligence.extractor import MeetingExtractor
from management_au_agent.intelligence.summarizer import MeetingSummarizer
from management_au_agent.schemas.audio import TranscriptSegment


class _MockOllamaClient:
    async def chat(self, system_prompt: str, _user_prompt: str) -> str:
        if "strict JSON" in system_prompt:
            return json.dumps(
                {
                    "action_items": [
                        {
                            "title": "Create release checklist",
                            "description": "Prepare Q4 release checklist",
                            "assignee": "SPEAKER_01",
                            "priority": "high",
                        }
                    ],
                    "decisions": [{"summary": "Ship on Friday", "owner": "SPEAKER_00"}],
                }
            )
        return "The team agreed to ship on Friday and assigned the release checklist."


class TestExtractionAndSummarization(unittest.IsolatedAsyncioTestCase):
    async def test_summarizer_with_mock_ollama(self) -> None:
        client = _MockOllamaClient()
        summarizer = MeetingSummarizer(client=client)  # type: ignore[arg-type]
        segments = [
            TranscriptSegment(start=0.0, end=2.0, text="We agreed to ship on Friday.", speaker="SPEAKER_00"),
            TranscriptSegment(start=2.0, end=4.0, text="I will create the release checklist.", speaker="SPEAKER_01"),
        ]
        summary = await summarizer.summarize(segments)
        self.assertIn("ship on Friday", summary.overview)
        self.assertEqual(len(summary.decisions), 1)
        self.assertEqual(len(summary.action_items), 1)
        self.assertEqual(summary.action_items[0].title, "Create release checklist")

    async def test_heuristic_fallback_extraction(self) -> None:
        segments = [
            TranscriptSegment(start=0.0, end=1.0, text="We decided to use SQLite.", speaker="SPEAKER_00"),
            TranscriptSegment(start=1.0, end=2.0, text="We need to schedule a follow up.", speaker="SPEAKER_01"),
        ]
        actions, decisions = MeetingExtractor._heuristic_extract(segments)
        self.assertEqual(len(decisions), 1)
        self.assertEqual(len(actions), 1)


if __name__ == "__main__":
    unittest.main()

