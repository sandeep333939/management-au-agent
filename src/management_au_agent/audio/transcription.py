"""Speech-to-text transcription powered by faster-whisper."""

from typing import Any

import numpy as np

from management_au_agent.core.config import get_settings
from management_au_agent.core.logging import get_logger
from management_au_agent.schemas.audio import TranscriptSegment

logger = get_logger(__name__)


class WhisperTranscriber:
    """Lazy-loading wrapper around faster-whisper's WhisperModel."""

    def __init__(
        self,
        model_size: str | None = None,
        device: str | None = None,
        compute_type: str | None = None,
        model: Any | None = None,
    ) -> None:
        settings = get_settings()
        self.model_size = model_size or settings.whisper_model
        self.device = device or settings.whisper_device
        self.compute_type = compute_type or settings.whisper_compute_type
        self._model = model

    def _get_model(self) -> Any:
        if self._model is None:
            from faster_whisper import WhisperModel

            logger.info(
                "Loading Whisper model=%s device=%s compute_type=%s",
                self.model_size,
                self.device,
                self.compute_type,
            )
            self._model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type,
            )
        return self._model

    def transcribe(self, audio: np.ndarray, language: str | None = None) -> list[TranscriptSegment]:
        """Transcribe a 16kHz float32 waveform into TranscriptSegment items."""
        if audio.size == 0:
            return []
        model = self._get_model()
        segments, _info = model.transcribe(audio, language=language, vad_filter=True)
        results: list[TranscriptSegment] = []
        for seg in segments:
            text = (getattr(seg, "text", "") or "").strip()
            if not text:
                continue
            results.append(
                TranscriptSegment(
                    start=float(getattr(seg, "start", 0.0)),
                    end=float(getattr(seg, "end", 0.0)),
                    text=text,
                )
            )
        return results

