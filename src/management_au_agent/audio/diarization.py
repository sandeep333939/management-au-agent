"""Speaker diarization and transcript speaker-turn alignment."""

from management_au_agent.schemas.audio import SpeakerSegment, TranscriptSegment


class SpeakerDiarizer:
    """Assigns speaker labels to transcript segments."""

    def assign_speakers(
        self,
        transcript: list[TranscriptSegment],
        speaker_segments: list[SpeakerSegment] | None = None,
    ) -> list[TranscriptSegment]:
        """Align transcript segments with speaker intervals by maximum overlap."""
        if not speaker_segments:
            return transcript

        aligned: list[TranscriptSegment] = []
        for seg in transcript:
            best_speaker = seg.speaker
            best_overlap = 0.0
            for spk in speaker_segments:
                overlap = max(0.0, min(seg.end, spk.end) - max(seg.start, spk.start))
                if overlap > best_overlap:
                    best_overlap = overlap
                    best_speaker = spk.speaker
            aligned.append(seg.model_copy(update={"speaker": best_speaker}))
        return aligned

