from types import SimpleNamespace
import unittest

import numpy as np

from management_au_agent.audio.diarization import SpeakerDiarizer
from management_au_agent.audio.transcription import WhisperTranscriber
from management_au_agent.schemas.audio import SpeakerSegment, TranscriptSegment


class _FakeWhisperModel:
    def transcribe(self, _audio: np.ndarray, language: str | None = None, vad_filter: bool = True):
        segments = [
            SimpleNamespace(start=0.0, end=2.0, text=" Hello team "),
            SimpleNamespace(start=2.1, end=4.0, text=" Let's review tasks "),
        ]
        return segments, {"language": language or "en"}


class TestTranscriptionAndDiarization(unittest.TestCase):
    def test_transcribe_with_injected_model(self) -> None:
        transcriber = WhisperTranscriber(model=_FakeWhisperModel())
        audio = np.ones(16000, dtype=np.float32)
        segments = transcriber.transcribe(audio)
        self.assertEqual(len(segments), 2)
        self.assertEqual(segments[0].text, "Hello team")

    def test_diarizer_assigns_overlapping_speaker(self) -> None:
        diarizer = SpeakerDiarizer()
        transcript = [TranscriptSegment(start=0.5, end=1.8, text="Hello team")]
        speakers = [
            SpeakerSegment(speaker="SPEAKER_01", start=0.0, end=1.5),
            SpeakerSegment(speaker="SPEAKER_02", start=1.5, end=3.0),
        ]
        aligned = diarizer.assign_speakers(transcript, speakers)
        self.assertEqual(aligned[0].speaker, "SPEAKER_01")


if __name__ == "__main__":
    unittest.main()

