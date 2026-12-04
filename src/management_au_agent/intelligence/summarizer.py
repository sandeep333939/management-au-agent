"""Meeting summarization combining LLM output and structured extraction."""

from management_au_agent.core.logging import get_logger
from management_au_agent.intelligence.extractor import MeetingExtractor
from management_au_agent.intelligence.ollama_client import OllamaClient
from management_au_agent.schemas.audio import TranscriptSegment
from management_au_agent.schemas.meeting import MeetingSummary

logger = get_logger(__name__)

_SUMMARY_SYSTEM_PROMPT = (
    "Summarize the following meeting transcript concisely in 2-4 sentences focusing on "
    "goals, outcomes, and next steps."
)


class MeetingSummarizer:
    """Produces a complete MeetingSummary from transcript segments."""

    def __init__(
        self,
        client: OllamaClient | None = None,
        extractor: MeetingExtractor | None = None,
    ) -> None:
        self.client = client or OllamaClient()
        self.extractor = extractor or MeetingExtractor(client=self.client)

    async def summarize(self, segments: list[TranscriptSegment]) -> MeetingSummary:
        """Generate overview, key points, decisions, and action items."""
        formatted = MeetingExtractor.format_transcript(segments)
        if not formatted:
            return MeetingSummary()

        actions, decisions = await self.extractor.extract(segments)
        overview = ""
        try:
            overview = await self.client.chat(_SUMMARY_SYSTEM_PROMPT, formatted)
        except Exception as exc:
            logger.debug("Falling back to extractive overview: %s", exc)
            overview = " ".join(seg.text.strip() for seg in segments[:3] if seg.text.strip())

        key_points = [seg.text.strip() for seg in segments[:5] if seg.text.strip()]
        return MeetingSummary(
            overview=overview,
            key_points=key_points,
            decisions=decisions,
            action_items=actions,
        )

