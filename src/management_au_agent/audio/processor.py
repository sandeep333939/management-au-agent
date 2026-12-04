"""Audio normalization, resampling, and PCM conversion utilities."""

import numpy as np
from scipy.signal import resample_poly


class AudioProcessor:
    """Converts raw PCM bytes to normalized float32 waveforms."""

    def __init__(self, target_sample_rate: int = 16000) -> None:
        self.target_sample_rate = target_sample_rate

    @staticmethod
    def pcm16_to_float32(pcm_bytes: bytes) -> np.ndarray:
        """Convert little-endian 16-bit signed PCM bytes to float32 in [-1.0, 1.0]."""
        if not pcm_bytes:
            return np.zeros(0, dtype=np.float32)
        usable_len = len(pcm_bytes) - (len(pcm_bytes) % 2)
        if usable_len == 0:
            return np.zeros(0, dtype=np.float32)
        samples = np.frombuffer(pcm_bytes[:usable_len], dtype=np.int16)
        return (samples.astype(np.float32) / 32768.0).clip(-1.0, 1.0)

    def resample(self, audio: np.ndarray, orig_rate: int) -> np.ndarray:
        """Resample a 1-D float32 audio array to target_sample_rate."""
        if orig_rate == self.target_sample_rate or audio.size == 0:
            return audio
        return resample_poly(audio, self.target_sample_rate, orig_rate).astype(np.float32)

    @staticmethod
    def compute_rms(audio: np.ndarray) -> float:
        """Compute root-mean-square energy of a waveform."""
        if audio.size == 0:
            return 0.0
        return float(np.sqrt(np.mean(np.square(audio, dtype=np.float64))))

