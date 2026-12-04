"""WebSocket endpoint for real-time audio streaming and meeting updates."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from management_au_agent.audio.ingestion import AudioIngestor
from management_au_agent.audio.vad import VoiceActivityDetector
from management_au_agent.core.logging import get_logger
from management_au_agent.schemas.audio import AudioChunk

logger = get_logger(__name__)
router = APIRouter(tags=["websocket"])


@router.websocket("/ws/audio/{meeting_id}")
async def audio_stream_ws(websocket: WebSocket, meeting_id: str) -> None:
    """Receive binary PCM16 audio chunks over WebSocket and emit VAD status."""
    await websocket.accept()
    ingestor = AudioIngestor()
    vad = VoiceActivityDetector()
    sequence_id = 0
    logger.info("WebSocket audio stream connected for meeting_id=%s", meeting_id)

    try:
        while True:
            data = await websocket.receive_bytes()
            chunk = AudioChunk(meeting_id=meeting_id, sequence_id=sequence_id, data=data)
            total_bytes = ingestor.push_chunk(chunk)
            vad_result = vad.detect_pcm16(data)
            sequence_id += 1
            await websocket.send_json(
                {
                    "meeting_id": meeting_id,
                    "sequence_id": sequence_id,
                    "buffered_bytes": total_bytes,
                    "is_speech": vad_result.is_speech,
                    "energy": round(vad_result.energy, 4),
                }
            )
    except WebSocketDisconnect:
        logger.info("WebSocket audio stream disconnected for meeting_id=%s", meeting_id)
        ingestor.clear_buffer(meeting_id)

