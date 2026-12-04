"""Energy-based Voice Activity Detection (VAD)."""

import numpy as np

from management_au_agent.audio.processor import AudioProcessor
from management_au_agent.schemas.audio import VADResult


class VoiceActivityDetector:
    """Detects speech activity from PCM audio or float32 waveforms."""

    def __init__(self, threshold: float = 0.02) -> None:
        self.threshold = threshold

    def detect_waveform(self, audio: np.ndarray) -> VADResult:
        """Evaluate whether a normalized waveform contains speech."""
        energy = AudioProcessor.compute_rms(audio)
        is_speech = energy >= self.threshold
        confidence = min(1.0, energy / max(self.threshold * 2.0, 1e-6))
        return VADResult(is_speech=is_speech, energy=energy, confidence=confidence)

    def detect_pcm16(self, pcm_bytes: bytes) -> VADResult:
        """Evaluate whether 16-bit PCM bytes contain speech."""
        waveform = AudioProcessor.pcm16_to_float32(pcm_bytes)
        return self.detect_waveform(waveform)

