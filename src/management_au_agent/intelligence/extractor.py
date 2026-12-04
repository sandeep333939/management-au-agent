"""Structured extraction of action items and decisions from meeting transcripts."""

import json
import re

from management_au_agent.core.logging import get_logger
from management_au_agent.intelligence.ollama_client import OllamaClient
from management_au_agent.schemas.audio import TranscriptSegment
from management_au_agent.schemas.meeting import ActionItemSchema, DecisionSchema

logger = get_logger(__name__)

_EXTRACTION_SYSTEM_PROMPT = (
    "You extract structured action items and decisions from meeting transcripts. "
    "Return strict JSON with keys 'action_items' (list of {title, description, assignee, priority}) "
    "and 'decisions' (list of {summary, owner})."
)


class MeetingExtractor:
    """Extracts action items and decisions using Ollama with heuristic fallback."""

    def __init__(self, client: OllamaClient | None = None) -> None:
        self.client = client or OllamaClient()

    @staticmethod
    def format_transcript(segments: list[TranscriptSegment]) -> str:
        """Format transcript segments into readable speaker-attributed lines."""
        return "\n".join(f"[{seg.speaker}] {seg.text}" for seg in segments if seg.text.strip())

    @staticmethod
    def _heuristic_extract(
        segments: list[TranscriptSegment],
    ) -> tuple[list[ActionItemSchema], list[DecisionSchema]]:
        action_items: list[ActionItemSchema] = []
        decisions: list[DecisionSchema] = []
        action_pattern = re.compile(r"\b(action|todo|follow up|will|need to|create|schedule)\b", re.I)
        decision_pattern = re.compile(r"\b(decided|agreed|approved|confirmed)\b", re.I)

        for seg in segments:
            text = seg.text.strip()
            if not text:
                continue
            if decision_pattern.search(text):
                decisions.append(DecisionSchema(summary=text, owner=seg.speaker))
            elif action_pattern.search(text):
                action_items.append(
                    ActionItemSchema(
                        title=text[:80],
                        description=text,
                        assignee=seg.speaker,
                    )
                )
        return action_items, decisions

    async def extract(
        self,
        segments: list[TranscriptSegment],
    ) -> tuple[list[ActionItemSchema], list[DecisionSchema]]:
        """Extract action items and decisions from transcript segments."""
        formatted = self.format_transcript(segments)
        if not formatted:
            return [], []

        try:
            raw = await self.client.chat(_EXTRACTION_SYSTEM_PROMPT, formatted)
            parsed = json.loads(raw)
            actions = [ActionItemSchema(**item) for item in parsed.get("action_items", [])]
            decisions = [DecisionSchema(**item) for item in parsed.get("decisions", [])]
            return actions, decisions
        except Exception as exc:
            logger.debug("Falling back to heuristic extraction: %s", exc)
            return self._heuristic_extract(segments)

