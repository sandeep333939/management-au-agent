# Project Context: `management-au-agent`

## Overview
`management-au-agent` is a Python 3.12+ FastAPI service for real-time meeting audio ingestion, voice activity detection (VAD), speech-to-text transcription, speaker diarization, LLM-backed action/decision extraction, persistent meeting memory, and autonomous action dispatching.

## Tech Stack
- **Web / API**: FastAPI, Uvicorn, WebSockets, static HTML/CSS/JS frontend (`static/`)
- **Audio & Speech**: `numpy`, `scipy`, `soundfile`, `faster-whisper`
- **Intelligence**: `ollama`, `langchain-ollama`, `httpx`
- **Persistence**: `sqlalchemy` (async), `aiosqlite` (SQLite)
- **Configuration & Logging**: `pydantic`, `pydantic-settings`, `python-dotenv`, `rich`
- **Observability**: `opentelemetry-api`, `opentelemetry-sdk`, `opentelemetry-instrumentation-fastapi`
- **Packaging**: `uv` (`pyproject.toml`, `uv.lock`, `requirements.txt`)

## Architecture & Modules (`src/management_au_agent/`)
- `main.py` / `__init__.py`: FastAPI application factory (`create_app`), lifespan DB/directory initialization, static UI serving (`/`), REST endpoints (`/health`, `/api/meetings`, `/api/meetings/{meeting_id}`), and `main()` Uvicorn entrypoint.
- `api/websocket.py`: WebSocket endpoint (`/ws/audio/{meeting_id}`) for streaming binary PCM16 audio chunks and returning real-time VAD energy/speech status.
- `audio/`:
  - `ingestion.py` (`AudioIngestor`): In-memory chunk buffering, raw `.pcm` export, and async file streaming.
  - `processor.py` (`AudioProcessor`): PCM16-to-float32 conversion, `scipy.signal.resample_poly` resampling, and RMS energy calculation.
  - `vad.py` (`VoiceActivityDetector`): Energy-based speech detection on waveforms and PCM16 bytes.
  - `transcription.py` (`WhisperTranscriber`): Lazy-loaded `faster-whisper` wrapper producing `TranscriptSegment` items.
  - `diarization.py` (`SpeakerDiarizer`): Overlap-based speaker label assignment across `SpeakerSegment` intervals.
- `intelligence/`:
  - `ollama_client.py` (`OllamaClient`): Async HTTP client for Ollama `/api/chat` and `/api/tags` health checks.
  - `extractor.py` (`MeetingExtractor`): Extracts `ActionItemSchema` and `DecisionSchema` via Ollama JSON output with regex heuristic fallback.
  - `summarizer.py` (`MeetingSummarizer`): Produces `MeetingSummary` combining overview generation, key points, decisions, and action items.
- `memory/` & `database/`:
  - `database/models.py`: SQLAlchemy ORM models (`MeetingModel`, `TranscriptSegmentModel`, `ActionItemModel`).
  - `database/connection.py`: Async engine, session factory (`get_session`), `init_db`, and `close_db`.
  - `memory/repository.py` (`MeetingRepository`) & `memory/manager.py` (`MemoryManager`): Async CRUD for meetings, transcripts, summaries, and local `.txt` transcript exports.
- `schemas/`: Pydantic v2 models in `audio.py`, `meeting.py`, and `actions.py`.
- `integrations/` & `actions/`:
  - `integrations/github_client.py` (`GitHubClient`): Async GitHub issue creation via REST API.
  - `integrations/calendar_client.py` (`CalendarClient`): Calendar event scheduling interface.
  - `actions/dispatcher.py` (`ActionDispatcher`): Routes `ActionRequest` (`github_issue`, `calendar_event`, `note`) to configured integrations or skips cleanly when unconfigured.
- `monitoring/telemetry.py`: Optional OpenTelemetry `TracerProvider` and FastAPI instrumentation (`OTEL_ENABLED`).
- `core/`: `config.py` (`Settings` via `.env`) and `logging.py` (`RichHandler`).

## Data & Tests
- `data/`: Local storage directories for `meetings/`, `transcripts/`, and `database/` (`meetings.db`).
- `tests/`: Unit test modules `test_audio.py`, `test_transcription.py`, `test_extraction.py`, `test_memory.py`, and `test_actions.py`.

