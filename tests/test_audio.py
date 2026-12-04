import unittest

import numpy as np

from management_au_agent.audio.ingestion import AudioIngestor
from management_au_agent.audio.processor import AudioProcessor
from management_au_agent.audio.vad import VoiceActivityDetector
from management_au_agent.schemas.audio import AudioChunk


class TestAudioPipeline(unittest.TestCase):
    def test_ingestor_buffers_chunks(self) -> None:
        ingestor = AudioIngestor()
        total = ingestor.push_chunk(AudioChunk(meeting_id="m1", data=b"\x00\x01\x02\x03"))
        self.assertEqual(total, 4)
        self.assertEqual(ingestor.get_buffer("m1"), b"\x00\x01\x02\x03")
        ingestor.clear_buffer("m1")
        self.assertEqual(ingestor.get_buffer("m1"), b"")

    def test_pcm16_conversion_and_vad(self) -> None:
        silence = np.zeros(1600, dtype=np.int16).tobytes()
        tone = (np.ones(1600, dtype=np.int16) * 8000).tobytes()

        vad = VoiceActivityDetector(threshold=0.05)
        self.assertFalse(vad.detect_pcm16(silence).is_speech)
        self.assertTrue(vad.detect_pcm16(tone).is_speech)

        waveform = AudioProcessor.pcm16_to_float32(tone)
        self.assertEqual(waveform.dtype, np.float32)
        self.assertGreater(AudioProcessor.compute_rms(waveform), 0.1)


if __name__ == "__main__":
    unittest.main()

